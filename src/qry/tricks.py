#!/usr/bin/env python3 -B
# tricks.py : four ways to make qry.py faster without changing one query.
# Each is a rewrite of the query, done once, before any row moves.
# tricks.md is the lecture; this file is the code it quotes.
#   python3 tricks.py --same     every demo: the same rows, with the tricks
#   python3 tricks.py --each     one query: each trick alone, then all four
#   python3 tricks.py --big      trick 5 again, where groups are large
import operator as op, os, time
from functools import partial
from qry import (Count, Eq, Expr, Neg, Sum, c, cli, ev, key, qry, run,
                 tables, the)

SEQ = (Expr, tuple, list)            # the parts of a query that nest

# -- names : what a query mentions ----------------------------------------
def names(x):
  "Every string in a query: its column names (and its constants)."
  if type(x) in SEQ: return [s for y in x for s in names(y)]
  if type(x) is dict: return names(list(x.values()))
  return [x] if type(x) is str else []

# -- trick 2 : look names up once, not once per row -----------------------
def full(x, cols):
  "x again, with each short column name swapped for its full one."
  if type(x) in SEQ: return type(x)(full(y, cols) for y in x)
  if type(x) is dict: return {k: full(v, cols) for k, v in x.items()}
  ks = [k for k in cols if type(x) is str and k.endswith("." + x)]
  return ks[0] if len(ks) == 1 else x

# -- trick 3 : carry only the columns the query names ---------------------
def narrow(rows, want):
  "The rows again, keeping only the columns named in want."
  ks = [k for r in rows[:1] for k in r
        if k in want or k.split(".")[-1] in want]
  return [{k: r[k] for k in ks} for r in rows]

# -- trick 4 : filter before joining --------------------------------------
def push(tabs, where):
  "Filter each table by the parts of where that name only it."
  rest = []
  for part in where[1:] if where[0] == "And" else [where]:
    hits = [i for i, t in enumerate(tabs)
            if any(key(r, s) for r in t[:1] for s in names(part))]
    if len(hits) != 1: rest += [part]
    else: tabs[hits[0]] = [r for r in tabs[hits[0]] if ev(part, r)]
  return rest

# -- trick 5 : aggregate as you go ----------------------------------------
def group(rows, by, **aggs):
  "As qry's group, but each group keeps a running total, not its rows."
  d = {}
  for r in rows:
    k = ev(by, r)
    if k not in d: d[k] = {}
    for name, (a, x) in aggs.items():
      v = ev(x, r)
      d[k][name] = step(a, v, *d[k][name]) if name in d[k] else (1, v)
  for k, acc in d.items():
    yield {by: k} | {name: report(a, *acc[name])
                     for name, (a, _) in aggs.items()}

def step(a, v, n, x):
  "The running (count, total) of aggregate a, after one more value v."
  if a == "Min": return n + 1, min(x, v)
  if a == "Max": return n + 1, max(x, v)
  return n + 1, (x if a == "Count" else x + v)

def report(a, n, x):
  "What aggregate a says, given its final count n and total x."
  return n if a == "Count" else x / n if a == "Mean" else x

# -- fast : qry, after the tricks -----------------------------------------
def fast(rows, tricks="2345", **kw):
  "The same rows as qry(rows, **kw), sooner. tricks: which ones to use."
  joins = kw.pop("join", [])
  joins = joins if type(joins) is list else [joins]
  tabs = [list(rows)] + [list(t) for t, _ in joins]
  ons = [on for _, on in joins]
  cols = [k for t in tabs for r in t[:1] for k in r]
  if "2" in tricks:                  # safe wherever a verb sees table rows
    ons = full(ons, cols)
    for v in ["where"] + ["sort"] * ("group" not in kw):
      if v in kw: kw[v] = full(kw[v], cols)
    if "group" in kw: kw["group"] = (kw["group"][0],
                                     full(kw["group"][1], cols))
  if "4" in tricks and "where" in kw:   # safe: these joins drop no rows
    rest = push(tabs, kw.pop("where"))
    if rest: kw["where"] = Expr(("And", *rest))
  if "3" in tricks and joins and ("select" in kw or "group" in kw):
    want = set(names([kw, ons]))     # safe: the answer's columns are fixed
    tabs = [narrow(t, want) for t in tabs]
  rows = qry(tabs[0], join=list(zip(tabs[1:], ons)),
             **{k: kw.pop(k) for k in ["where"] if k in kw})
  if "5" in tricks and "group" in kw:
    by, aggs = kw.pop("group"); rows = group(rows, by, **aggs)
  return qry(rows, **kw)

# -- eg : tests (each one checks its answer) ------------------------------
def german(T, f=qry, **kw):
  "Units bought per German customer: three tables, where, group, sort."
  return list(f(T.item, **kw,
                join=[(T.ord, Eq(T.item.ord, T.ord.id)),
                      (T.cust, Eq(T.ord.cust, T.cust.id))],
                where=Eq(T.cust.country, "Germany"),
                group=(T.cust.name, dict(units=Sum(c.qty))),
                sort=Neg(c.units)))

def hardGerman(T):
  "The same, by hand."
  cust = {r["cust.id"]: r["cust.name"] for r in T.cust
          if r["cust.country"] == "Germany"}
  ords = {r["ord.id"]: cust[r["ord.cust"]] for r in T.ord
          if r["ord.cust"] in cust}
  d = {}
  for r in T.item:
    if r["item.ord"] in ords:
      k = ords[r["item.ord"]]; d[k] = d.get(k, 0) + r["item.qty"]
  return sorted(d.items(), key=op.itemgetter(1), reverse=True)

def msecs(f, reps=20):
  "The fastest of reps runs of f, in milliseconds; and what f returned."
  best = 1E32
  for _ in range(reps):
    t = time.perf_counter(); out = f()
    best = min(best, 1000 * (time.perf_counter() - t))
  return best, out

def eg_same():
  "every demo returns the same rows with the tricks as without"
  T = tables(the.dir)
  for f in sorted(os.listdir(the.demos)):
    if not f.endswith(".qry"): continue
    text = open(os.path.join(the.demos, f)).read()
    t1, a = msecs(partial(run, text, T))
    t2, b = msecs(partial(run, text, T, fast))
    assert a == b, f
    print(f"  {f:16} {len(a):4} rows   qry {t1:6.2f}   fast {t2:6.2f}"
          f"   {t1 / t2:4.1f}x")

def eg_each():
  "units per German customer: each trick alone, all four, and by hand"
  T = tables(the.dir); t0, want = msecs(partial(german, T))
  print(f"  plain qry        {t0:6.2f} msecs")
  for tricks in ["2", "3", "4", "5", "2345"]:
    t, got = msecs(partial(german, T, fast, tricks=tricks))
    assert got == want, tricks
    print(f"  tricks {tricks:9} {t:6.2f} msecs  {t0 / t:5.1f}x")
  t, got = msecs(partial(hardGerman, T))
  assert got == [tuple(r.values()) for r in want]
  print(f"  by hand          {t:6.2f} msecs  {t0 / t:5.1f}x")

def eg_big():
  "trick 5 as groups grow: units per product, over more and more items"
  T = tables(the.dir)
  kw = dict(group=(c.prod, dict(units=Sum(c.qty), lines=Count(c.qty))))
  for copies in [1, 10, 100]:
    rows = list(T.item) * copies
    t1, a = msecs(partial(run1, qry, rows, kw), 2)
    t2, b = msecs(partial(run1, fast, rows, kw | dict(tricks="5")), 2)
    assert a == b
    print(f"  {len(rows):6} rows  {len(rows) // len(a):5} per group   qry"
          f" {t1:8.2f} msecs   trick 5 {t2:7.2f} msecs  {t1 / t2:4.1f}x")

def run1(f, rows, kw): return list(f(rows, **kw))

def eg_all():
  "run every test"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
