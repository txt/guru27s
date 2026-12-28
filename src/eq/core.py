# core.py : write rules as Python; find the worlds where most of them hold.
#   a == b - c    a depends on b and c: it moves with b, against c
# Each name is down, std or up (-1, 0, 1). Up plus down could be anything.
# A world gives names values, so that as many rules hold as possible.
import operator as o, random
from collections import Counter

OPS = {"+": o.add, "-": o.sub, "==": o.eq}

class Expr:
  def __init__(i, op, *kids): i.op, i.kids = op, kids

  def __add__(i, j):  return Expr("+", i, j)    # x + 3
  def __radd__(i, j): return Expr("+", j, i)    # 3 + x
  def __sub__(i, j):  return Expr("-", i, j)
  def __rsub__(i, j): return Expr("-", j, i)
  def __neg__(i):     return Expr("-", 0, i)
  def __eq__(i, j):   return rule("==", i, j)   # a == b + x: a rule
  def __or__(i, j):   return Expr("|", i, j)    # x | f
  def __ror__(i, j):  return Expr("|", j, i)    # 3 | x

  def __bool__(i): raise TypeError("symbolic; has no truth value")
  def __repr__(i): return f"({i.kids[0]} {i.op} {i.kids[1]})"

class Var(Expr):
  def __init__(i, name): i.name = name
  def __repr__(i): return i.name

def ev(e, env):
  if isinstance(e, Var):  return env[e.name]
  if isinstance(e, Expr): return OPS[e.op](*[ev(k, env) for k in e.kids])
  return e

# -- rules ----------------------------------------------------------------
RULES = []                       # every ==, in the order written

def rule(op, x, y):
  "Make a rule; remember it."
  if isinstance(x, Expr) and not isinstance(x, Var):
    raise TypeError(f"left of == must be one name, not {x}")
  RULES.append(Expr(op, x, y)); return RULES[-1]

def atoms(names):
  "One Var per word."
  return map(Var, names.split())

# -- qualitative values ---------------------------------------------------
VALS = {-1: "down", 0: "std", 1: "up"}

def sign(n): return (n > 0) - (n < 0)

def qual(op, x, y):
  "All the values that x op y might have."
  y = {"+": y, "-": -y}[op]
  return list(VALS) if x and x == -y else [sign(x + y)]

# -- worlds ---------------------------------------------------------------
def shuffled(xs): xs = list(xs); return random.sample(xs, len(xs))

def put(x, v, w):
  "World w, plus x=v. None if x is already something else."
  if not isinstance(x, Var): return w if sign(x) == v else None
  return w | {x.name: v} if w.get(x.name, v) == v else None

def ways(e, want, w, rules):
  "Each way to grow world w so that e is want (or, if None, anything)."
  if want is None:
    for v in shuffled(VALS): yield from ways(e, v, w, rules)
  elif isinstance(e, Var) or not isinstance(e, Expr):
    if (w1 := put(e, want, w)) is not None:
      why = [r for r in rules if w1 != w and str(r.kids[0]) == str(e)]
      if not why: yield w1                            # known, or a leaf
      for r in shuffled(why): yield from ways(r.kids[1], want, w1, rules)
  elif e.op == "==":
    if (w1 := put(e.kids[0], want, w)) is not None:
      yield from ways(e.kids[1], want, w1, rules)
  else:
    for x, y in shuffled((x, y) for x in VALS for y in VALS):
      if want in qual(e.op, x, y):
        for w1 in ways(e.kids[0], x, w, rules):
          yield from ways(e.kids[1], y, w1, rules)

def losers(todo, lost):
  "Shuffle, but what lost most often tends to go first."
  return sorted(todo, reverse=True, key=lambda ev:
                random.random() ** (1 / (1 + lost[str(ev[0])])**2))

def world(facts, goals, lost):
  "Grow one world: goals first, then rules; skip what cannot be added."
  w, goals = dict(facts), [(Var(k), v) for k, v in goals.items()]
  todo = losers(goals, lost) + losers([(r, None) for r in RULES], lost)
  for e, v in todo:                    # chase rules; if that fails, assume
    w = next(ways(e, v, w, RULES), None) or next(ways(e, v, w, []), w)
  held = frozenset(str(e) for e, v in todo if any(ways(e, v, w, [])))
  lost.update({str(e) for e, _ in todo} - held)
  return w, held

def worlds(facts={}, goals={}, n=100):
  "{what holds: {name: values seen}}, from n tries. Skips subsets."
  out, lost = {}, Counter()
  for _ in range(n):
    w, held = world(facts, goals, lost)
    seen = out[held] = out.get(held, {})         # same rules? same world
    for k, v in w.items(): seen[k] = seen.get(k, set()) | {v}
  return {h: seen for h, seen in out.items()
          if not any(h < h1 for h1 in out)}

def show(facts={}, goals={}, n=100):
  "Print each world, and the rules it had to give up."
  print("\nfacts", facts, "goals", goals)
  for held, seen in worlds(facts, goals, n).items():
    print(" ", *[k + "=" + ("any" if len(vs) == len(VALS) else
                            "|".join(VALS[v] for v in sorted(vs)))
                 for k, vs in sorted(seen.items())])
    for r in RULES:
      if str(r) not in held: print("      but not", r)

# -- main -----------------------------------------------------------------
if __name__ == "__main__":
  speed, pressure, defects, morale = atoms("speed pressure defects morale")

  speed   == pressure
  speed   == -defects
  defects == pressure
  morale  == speed - pressure

  show(facts=dict(pressure=1))
  show(facts=dict(pressure=1), goals=dict(morale=1))
