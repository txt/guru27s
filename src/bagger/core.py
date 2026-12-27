#!/usr/bin/env python3 -B
# core.py : rules that fire on rows. Facts are rows (dicts) in named
# tables: the working memory, wm. A rule has an If: some tables, and a
# test on one row from each (the test is a qry expression: see
# ../qry/qry.py). It may have an Unless, of the same shape: rows that
# must not be there (its test also sees the If's rows). Its Then is a
# function that changes the tables, and returns a few words on that.
#   Rule(name, If=, Then=, Unless=)  make one (its parts go by keyword)
#   matches(wm, rule)              the rows a rule could fire on, now
#   run(groups, wm)                each group in turn: find every match,
#                                  fire the first one not yet fired;
#                                  repeat, till none is left
# Refraction: a rule never fires twice on the same rows. But a changed
# row is a new row; and a match that goes away, then comes back, is new.
# No rule with a name, and no data, is in here: see plugins.py.
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
import os, sys
from types import SimpleNamespace as o

sys.path.insert(0, os.path.join(os.path.dirname(
                     os.path.abspath(__file__)), "../qry"))  # qry, cli
from qry import ev, c, Eq, Gt, Lt
from cli import cli

the = o(steps=1000)                  # most rules fired in one run

def Rule(name, *, If, Then, Unless=None):
  "If, Unless: (tables, test). Then: a function of wm and the rows."
  return o(name=name, If=If, Then=Then, Unless=Unless)

def pick(wm, tables, test, seen):
  "Each way to add a row from each table to seen, and pass the test."
  def go(names, rows, seen):
    if names:
      for r in getattr(wm, names[0]):
        yield from go(names[1:], rows + [r], seen | r)
    elif ev(test, seen): yield rows, seen
  return go(tables.split(), [], seen)

def matches(wm, rule):
  "Rows the rule's If is true of, and for which its Unless finds none."
  for rows, seen in pick(wm, *rule.If, {}):
    if not (rule.Unless and any(pick(wm, *rule.Unless, seen))): yield rows

def run(groups, wm, steps=1000):
  "Each group in turn: match, pick one, act; till none. Yields each act."
  done = set()
  for group, rules in groups.items():
    while steps > 0:
      live = {(rule.name, *[(id(r), *r.values()) for r in rows]):
              (rule, rows) for rule in rules for rows in matches(wm, rule)}
      done &= live.keys()                # forget what no longer matches
      new = [k for k in live if k not in done]
      if not new: break
      rule, rows = live[new[0]]          # first rule; its first rows
      done.add(new[0]); steps -= 1
      yield group, rule.name, rule.Then(wm, *rows)

# -- eg : checks, on toy rules --------------------------------------------
def Toy(): return o(n=[dict(x=1), dict(x=2), dict(x=3)],
                    m=[dict(y=2), dict(y=3)])

def note(wm, r): return f"saw {r['x']}"
def less(wm, r): r["x"] -= 1; return f"now {r['x']}"
def make(wm, r): wm.m += [dict(y=r["x"])]; return "made"
def eat(wm, r): wm.m.remove(r); return "ate"

def eg_pick():
  "one row from each table: the pairs where x is less than y"
  got = [(a["x"], b["y"])
         for (a, b), _ in pick(Toy(), "n m", Lt(c.x, c.y), {})]
  print(" ", got); assert got == [(1, 2), (1, 3), (2, 3)]

def eg_refract():
  "a rule that changes nothing fires once per row, then stops"
  rules = dict(all=[Rule("note", If=("n", Gt(c.x, 0)), Then=note)])
  got = list(run(rules, Toy())); print(" ", got)
  assert [said for _, _, said in got] == ["saw 1", "saw 2", "saw 3"]

def eg_changed():
  "a changed row is a new row: count each x down to zero"
  rules = dict(all=[Rule("less", If=("n", Gt(c.x, 0)), Then=less)])
  wm = Toy(); got = list(run(rules, wm)); print(" ", len(got), wm.n)
  assert len(got) == 6 and wm.n == [dict(x=0)] * 3

def eg_groups():
  "groups run in order; in a group, the first rule that can, fires"
  rules = dict(a=[Rule("less", If=("n", Gt(c.x, 2)), Then=less),
                  Rule("note", If=("n", Gt(c.x, 0)), Then=note)],
               b=[Rule("less", If=("n", Gt(c.x, 0)), Then=less)])
  got = [(g, name) for g, name, _ in run(rules, Toy())]; print(" ", got)
  assert got == [("a", "less")] + [("a", "note")] * 3 + [("b", "less")] * 5

def eg_unless():
  "Unless sees the If's rows: note each x that no y equals"
  rules = dict(all=[Rule("note", If=("n", Gt(c.x, 0)),
                         Unless=("m", Eq(c.x, c.y)), Then=note)])
  got = [said for _, _, said in run(rules, Toy())]; print(" ", got)
  assert got == ["saw 1"]

def eg_again():
  "a match that goes away, then comes back, fires again (so: -steps)"
  rules = dict(all=[Rule("eat", If=("m", Eq(c.y, 1)), Then=eat),
                    Rule("make", If=("n", Eq(c.x, 1)),
                         Unless=("m", Eq(c.x, c.y)), Then=make)])
  got = [name for _, name, _ in run(rules, Toy(), 6)]; print(" ", got)
  assert got == ["make", "eat"] * 3

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
