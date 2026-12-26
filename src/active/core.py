#!/usr/bin/env python3 -B
# core.py : active learning: when labels cost, ask for few. Sort the
# labelled rows: the top sqrt(n) are "best", the others "rest". A Bayes
# classifier says how much an unlabelled row looks like each (b, r). A
# score function (the strategy: see plugins.py) rates the row from b, r
# and q, the share of the budget not yet spent. The top row is labelled
# next. Repeat. The test is a hold-out: learn on half the rows; guess
# that each row of the other half is as good as its nearest labelled
# row; label the top `check` guesses; report the best one.
#   like, likes           how much a row looks like the rows of a table
#   bestRest(tbl, done)   the labelled rows, as two tables
#   active(tbl, rows, score)   the learner; yields every step
#   holdout(tbl, done, test)   the best row the labels find in the test
#   trial(tbl, score, seed)    one seed: shuffle, learn on half
#   files(dir)            the data sets in a directory, and its folders
# No strategy, and no screen, is in here: see plugins.py and tui.py.
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "+" or "-" is a goal (more, or less, is better); "X" skips.
import glob, math, os, random, sys
from types import SimpleNamespace as o

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))      # src/ holds lib and data
from lib import cli, csv
from data import Sym, Tbl, clone, distx, disty, sd, win

the = o(dir=os.path.normpath(HERE + "/../../etc/data"),  # the csv files
        data="misc/auto93",          # which of those (config/SS-A, ...)
        init=4, budget=45,           # labels: at random first; in all
        check=5)                     # test rows labelled, at the end

def like(col, v, prior, m=2):
  "P(v | column): symbols by counts, numbers by a bell curve."
  if type(col) is Sym:
    return (col.get(v, 0) + m * prior) / (sum(col.values()) + m)
  s = sd(col) + 1e-32
  return min(1, math.exp(-(v - col[1]) ** 2 / (2 * s * s))
                / (s * (2 * math.pi) ** .5))

def likes(tbl, row, n):
  "P(row | table): the table's share of n rows, times each cell's like."
  prior = (len(tbl.rows) + 1) / (n + 2)
  out = prior
  for at in tbl.cols.x:
    if row[at] != "?":
      out *= max(1e-32, like(tbl.cols.all[at], row[at], prior))
  return out

def bestRest(tbl, done):
  "Two tables: the top sqrt(n) of the labelled rows, and the others."
  lab = clone(tbl, done)                         # all we know about y
  def d(row): return disty(lab, row)
  rows = sorted(done, key=d)
  n = round(len(rows) ** .5)
  return clone(tbl, rows[:n]), clone(tbl, rows[n:])

def active(tbl, rows, score, init=4, budget=45):
  "Label `init` rows; then the row `score` likes most. Yields each step."
  done, todo = rows[:init], rows[init:]
  while True:
    best, rest = bestRest(tbl, done)
    n, q = len(done), 1 - len(done) / budget
    def want(row):
      return score(likes(best, row, n), likes(rest, row, n), q)
    nxt = max(todo, key=want) if todo and n < budget else None
    yield o(done=done, best=best, rest=rest, next=nxt)
    if not nxt: return
    todo.remove(nxt); done += [nxt]

def holdout(tbl, done, test, check=5):
  "Guess by nearest labelled row; label the top guesses; return the best."
  lab = clone(tbl, done)
  def guess(row):
    def gap(r): return distx(tbl, row, r)
    return disty(lab, min(done, key=gap))
  top = sorted(test, key=guess)[:check]
  lab = clone(tbl, done + top)
  def d(row): return disty(lab, row)
  return min(top, key=d)

def files(dir):
  "The csv files under `dir` whose first line names a goal: their names."
  def goals(f):
    with open(f, encoding="utf-8") as s:
      return any(name[-1:] in ["+", "-"]
                 for name in s.readline().strip().split(","))
  def order(name): return "/" in name, name      # folders go last
  there = glob.glob(os.path.join(dir, "**", "*.csv"), recursive=True)
  return sorted((os.path.relpath(f, dir)[:-4] for f in there if goals(f)),
                key=order)

def trial(tbl, score, seed=1, init=4, budget=45):
  "One seed: learn on half the rows. Yields each step, with the test rows."
  random.seed(seed); rows = tbl.rows[:]; random.shuffle(rows)
  half = len(rows) // 2
  for s in active(tbl, rows[:half], score, init, budget):
    s.test = rows[half:half + 1000]; yield s

# -- eg : checks: --x runs eg_x (see lib.py) ------------------------------
def eg_files():
  "the data sets in -dir that have goals"
  print(" ", *files(the.dir))
  assert the.data in files(the.dir)

def eg_active():
  "label rows that look like the best: the best found beats an average row"
  tbl = Tbl(csv(os.path.join(the.dir, the.data + ".csv")))
  def b(b, r, q): return b
  for s in trial(tbl, b, 1, the.init, the.budget):
    if len(s.done) % 10 == 0 or not s.next:
      found = holdout(tbl, s.done, s.test, the.check)
      print(f"  {len(s.done):3} labels: best {len(s.best.rows)}, rest "
            f"{len(s.rest.rows)}, win {win(tbl)(found):4.0f}")
  assert len(s.done) == the.budget and 0 < win(tbl)(found) <= 100

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
