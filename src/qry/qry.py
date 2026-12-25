#!/usr/bin/env python3 -B
# qry.py : a tiny SQL over rows (dicts), built from generators. A query
# is data: nested tuples made by And, Gt, Mean and friends. No lambdas.
#   python3 qry.py -h                      every command and setting
#   python3 qry.py --all                   run every test
#   python3 qry.py --tui                   browse the demos (qrytui.py)
#   python3 qry.py -dir D --tui            the same, on the csv files in D
#   qry(T.prod, join=(T.cat, Eq(T.prod.cat, T.cat.id)),
#               where=Gt(c.price, 20), sort=T.cat.name)
# T.prod is a table (the rows of prod.csv); T.prod.price names its price
# column; c.price is the short form, for when only one table has a price.
# Whatever order the keywords are written in, the verbs run as: join,
# where, group, having, sort, select, distinct, limit.
import operator as op, os, sys, time
from functools import partial
from types import SimpleNamespace as o
from cli import cli, coerce

# -- the : settings (-key value changes one) ------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
the = o(dir=os.path.join(HERE, "../../etc/data/northwind"),  # csv files
        demos=os.path.join(HERE, "demos"),                   # queries
        editor="nano --rcfile=" + os.path.join(HERE, "qry.nanorc"))

# -- expressions : (op, args...), a column name, or a constant ------------
def every(*a): return all(a)
def some(*a): return any(a)
def within(x, xs): return x in xs
def mean(xs): return sum(xs) / len(xs)

OPS = dict(Lt=op.lt, Le=op.le, Gt=op.gt, Ge=op.ge, Eq=op.eq, Ne=op.ne,
           Add=op.add, Sub=op.sub, Mul=op.mul, Div=op.truediv, 
           Neg=op.neg, Not=op.not_, In=within, And=every, Or=some)
AGGS = dict(Count=len, Sum=sum, Min=min, Max=max, Mean=mean)

SHOW = dict(Lt="<", Le="<=", Gt=">", Ge=">=", Eq="==", Ne="!=", Add="+",
            Sub="-", Mul="*", Div="/", In="in", And="and", Or="or")

class Expr(tuple):
  "A query: (op, args...). Prints the way SQL would write it."
  def __repr__(i):
    if i[0] in SHOW:
      return "(" + f" {SHOW[i[0]]} ".join(map(str, i[1:])) + ")"
    return f"{i[0].lower()}({', '.join(map(str, i[1:]))})"

def expr(*a): return Expr(a)
for k in {**OPS, **AGGS}: globals()[k] = partial(expr, k)  # Gt(x,y)

class Cols:
  "c.price is the string 'price': a column's short name, without quotes."
  def __getattr__(i, k): return k
c = Cols()

def key(r, x):
  "The key of row r that x names: in full, or as a unique short name."
  if x in r: return x
  ks = [k for k in r if k.endswith("." + x)]
  if len(ks) > 1: raise KeyError(f"{x} could be any of {' '.join(ks)}")
  return ks[0] if ks else None

def ev(x, r):
  "Value of x on row r: x is (op, args...), a column name, or a constant."
  if type(x) is Expr: return OPS[x[0]](*[ev(y, r) for y in x[1:]])
  if type(x) is str and (k := key(r, x)): return r[k]
  return x

# -- verbs : each takes rows, yields rows ---------------------------------
def where(rows, x):
  "Keep the rows where x is true."
  for r in rows:
    if ev(x, r): yield r

def join(rows, other, on):
  "Pair rows with other's rows where `on` is true. Eq(a, b) is indexed."
  other = list(other); _, a, b = on if on[0] == "Eq" else (0, 0, 0)
  if other and type(b) is str and not key(other[0], b): a, b = b, a
  if other and type(b) is str and key(other[0], b):   # b is other's column
    d = {}
    for y in other: d[ev(b, y)] = d.get(ev(b, y), []) + [y]
    for x in rows: yield from ({**x, **y} for y in d.get(ev(a, x), []))
  else:
    for x in rows:
      for y in other:
        if ev(on, xy := {**x, **y}): yield xy

def group(rows, by, **aggs):
  "One row per value of column `by`, plus each name=Agg(x)."
  d = {}
  for r in rows: d[ev(by, r)] = d.get(ev(by, r), []) + [r]
  for k, rs in d.items():
    yield {by: k} | {name: AGGS[a]([ev(x, r) for r in rs])
                     for name, (a, x) in aggs.items()}

def select(rows, x):
  "Each row becomes x's value; a list keeps columns, a dict names values."
  for r in rows:
    yield ({k: ev(k, r) for k in x} if type(x) is list else
           {k: ev(v, r) for k, v in x.items()} if type(x) is dict else
           ev(x, r))

def distinct(rows, on=True):
  "Drop repeats."
  seen = []
  for r in rows:
    if r not in seen: seen += [r]; yield r

def sort(rows, x):
  "Smallest x first (use Neg for largest first)."
  yield from sorted(rows, key=partial(ev, x))

def limit(rows, n):
  "Stop after n rows."
  for _, r in zip(range(n), rows): yield r

# -- qry : the verbs, chained ---------------------------------------------
VERBS = dict(join=join, where=where, group=group, having=where,
             sort=sort, select=select, distinct=distinct, limit=limit)

def qry(rows, **kw):
  "Run the verbs named in kw, always in the order of VERBS."
  for verb, f in VERBS.items():
    if verb in kw:
      a = kw[verb]
      if verb == "join":                     # one (table, on), or a list
        for t, on in a if type(a) is list else [a]: rows = f(rows, t, on)
      else: rows = f(rows, a[0], **a[1]) if verb == "group" else f(rows, a)
  return rows

# -- tables : csv files, and queries kept as text -------------------------
class Table:
  "The rows of one csv file. T.prod.price is the name 'prod.price'."
  def __init__(i, name, file):
    with open(file, encoding="utf-8") as fp:
      src = ([coerce(x) for x in s.split(",")] for s in fp if s.strip())
      i._names = [f"{name}.{k}" for k in next(src)]
      i._rows = [dict(zip(i._names, r)) for r in src]
  def __iter__(i): return iter(i._rows)
  def __len__(i): return len(i._rows)
  def __getattr__(i, k):
    s = i._names[0].split(".")[0] + "." + k
    if k[0] != "_" and s in i._names: return s
    raise AttributeError(f"no column {s}")

def tables(dir):
  "o(name=Table) for each csv in dir; a '-' in a file name becomes '_'."
  return o(**{k: Table(k, os.path.join(dir, f))
              for f in sorted(os.listdir(dir)) if f.endswith(".csv")
              for k in [f[:-4].replace("-", "_")]})

def run(text, T, qry=qry):
  "Rows of the query in text, which may use qry, c, T and the builders."
  env = {k: globals()[k] for k in [*OPS, *AGGS, "c"]}
  env |= dict(T=T, dict=dict, qry=qry)
  return list(eval(text.strip(), {"__builtins__": {}}, env))

# -- eg : tests (each one checks its answer) ------------------------------
CARS = [dict(name=n, cyl=y, mpg=m) for n, y, m in
        [("a", 4, 30), ("b", 4, 40), ("c", 8, 10), ("d", 8, 20),
         ("e", 6, 25)]]
SIZE = [dict(cyls=4, size="small"), dict(cyls=8, size="big")]

def eg_expr():
  "a query is data: nested tuples"
  q = And(Gt(c.mpg, 10), Eq(c.cyl, 4)); print(q)
  assert q == ("And", ("Gt", "mpg", 10), ("Eq", "cyl", 4))
  assert ev(q, CARS[0]) and not ev(q, CARS[2])

def eg_where():
  "where, sort, select: 4 cylinder cars over 10 mpg, best first"
  got = list(qry(CARS, where=And(Gt(c.mpg, 10), Eq(c.cyl, 4)),
                       sort=Neg(c.mpg), select=c.name)); print(got)
  assert got == ["b", "a"]

def eg_select():
  "select an expression; limit: the two best mpg per cylinder"
  got = list(qry(CARS, select=Div(c.mpg, c.cyl), sort=Neg(c.mpg),
                       limit=2)); print(got)
  assert got == [10.0, 7.5]

def eg_columns():
  "select a list keeps columns; a dict names computed ones"
  got = list(qry(CARS, where=Eq(c.cyl, 8), select=[c.name, c.mpg]))
  new = list(qry(CARS, limit=1, select=dict(car=c.name,
                                            ratio=Div(c.mpg, c.cyl))))
  print(got, new)
  assert got == [dict(name="c", mpg=10), dict(name="d", mpg=20)]
  assert new == [dict(car="a", ratio=7.5)]

def eg_group():
  "join, group, having: how many cars, and their mean mpg, per size"
  got = list(qry(CARS, join=(SIZE, Eq(c.cyl, c.cyls)),
                       group=(c.size, dict(n=Count(c.name),
                                           mpg=Mean(c.mpg))),
                       having=Gt(c.n, 1), sort=c.size))
  for row in got: print(row)
  assert got == [dict(size="big", n=2, mpg=15),
                 dict(size="small", n=2, mpg=35)]

def eg_join():
  "a join that is not Eq: each car, with the sizes it has outgrown"
  got = list(qry(CARS, join=(SIZE, Gt(c.cyl, c.cyls)),
                       select=[c.name, c.size])); print(got)
  assert len(got) == 3 and got[0] == dict(name="c", size="small")

def eg_distinct():
  "distinct, In: the cylinder counts; then the cars with 6 or 8"
  got = list(qry(CARS, select=c.cyl, distinct=True, sort=c.cyl))
  big = list(qry(CARS, where=In(c.cyl, [6, 8]), select=c.name))
  print(got, big)
  assert got == [4, 6, 8] and big == ["c", "d", "e"]

def eg_tables():
  "every csv in -dir is a table, which knows its columns"
  T = tables(the.dir)
  for k, t in vars(T).items(): print(f"  T.{k:8} {len(t):5} rows")
  assert len(T.ord) == 830 and len(T.item) == 2155
  assert T.prod.price == "prod.price"
  try: T.prod.prize; assert False
  except AttributeError as e: print(" ", e)

def eg_names():
  "after a join, a short name two tables share must be spelt in full"
  T = tables(the.dir)
  both = list(qry(T.prod, join=(T.cat, Eq(T.prod.cat, T.cat.id)),
                          limit=1))[0]
  print(" ", ev(T.cat.name, both), "|", ev(T.prod.name, both),
        "|", ev(c.price, both))
  assert ev(T.cat.name, both) == "Beverages" and ev(c.price, both) == 18
  try: ev(c.name, both); assert False
  except KeyError as e: print(" ", e)

def eg_demos():
  "every query in -demos runs, and finds some rows"
  T = tables(the.dir)
  for f in sorted(os.listdir(the.demos)):
    if f.endswith(".qry"):
      rows = run(open(os.path.join(the.demos, f)).read(), T)
      print(f"  {f:22} {len(rows):5} rows"); assert rows, f

def hardWhere(T):
  "By hand: the customers in Germany."
  return [(r["cust.id"], r["cust.name"], r["cust.city"])
          for r in T.cust if r["cust.country"] == "Germany"]

def hardGroup(T):
  "By hand: how many customers per country, most first."
  d = {}
  for r in T.cust: d[r["cust.country"]] = d.get(r["cust.country"], 0) + 1
  return sorted(d.items(), key=op.itemgetter(1), reverse=True)

def hardJoins(T):
  "By hand: three tables; the customers who bought over 3000 units."
  cust = {r["cust.id"]: r["cust.name"] for r in T.cust}
  ords = {r["ord.id"]: cust[r["ord.cust"]] for r in T.ord}
  units, lines = {}, {}
  for r in T.item:
    k = ords[r["item.ord"]]
    units[k] = units.get(k, 0) + r["item.qty"]
    lines[k] = lines.get(k, 0) + 1
  return sorted(((k, n, lines[k]) for k, n in units.items() if n > 3000),
                key=op.itemgetter(1), reverse=True)

def eg_speed(reps=20):
  "the same three queries by hand, and through qry: same rows; how slow?"
  T = tables(the.dir)
  def secs(f):
    t = time.perf_counter(); out = f(); return time.perf_counter() - t, out
  def fastest(f): return min(secs(f) for _ in range(reps))
  def soft(kw): return list(qry(**kw))
  for f, kw in [
      (hardWhere, dict(rows=T.cust, where=Eq(c.country, "Germany"),
                       select=[c.id, c.name, c.city])),
      (hardGroup, dict(rows=T.cust, sort=Neg(c.n),
                       group=(c.country, dict(n=Count(c.id))))),
      (hardJoins, dict(rows=T.item, having=Gt(c.units, 3000),
                       join=[(T.ord, Eq(T.item.ord, T.ord.id)),
                             (T.cust, Eq(T.ord.cust, T.cust.id))],
                       group=(T.cust.name, dict(units=Sum(c.qty),
                                                lines=Count(c.qty))),
                       sort=Neg(c.units)))]:
    t1, a = fastest(partial(f, T))
    t2, b = fastest(partial(soft, kw))
    assert a == [tuple(r.values()) for r in b], f.__name__
    print(f"  {f.__name__[4:].lower():6} by hand {1e6 * t1:7.0f} usecs"
          f"   qry {1e6 * t2:7.0f} usecs   qry is {t2 / t1:4.0f}x slower")

def eg_tui():
  "the browser: pick a demo, see its rows; enter edits it (in -editor)"
  import qrytui; qrytui.start(sys.modules[__name__])

def eg_all():
  "run every test"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k not in ("eg_all", "eg_tui"):
      print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
