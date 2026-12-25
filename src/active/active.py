#!/usr/bin/env python3 -B
# active.py : active learning: when labels cost, ask for few. Sort the
# labelled rows: the top sqrt(n) are "best", the others "rest". A Bayes
# classifier says how much an unlabelled row looks like each (b, r). A
# strategy (see strategies.py) scores the row from b, r and q, the share
# of the budget not yet spent. The top row is labelled next. Repeat.
# The test is a hold-out: learn on half the rows; guess that each row of
# the other half is as good as its nearest labelled row; label the top
# -check guesses; report the best one's win (100 = as good as the best
# row there is, 0 = an average row).
#   python3 active.py -h              every command and setting
#   python3 active.py --compare       every strategy, many seeds
#   python3 active.py --files         the data sets beside -file
#   python3 active.py --duel          -how against -vs: same, or better?
#   python3 active.py --watch         one run of each, label by label
#   python3 active.py --tui           the duel, as a screen (activetui.py)
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "+" or "-" is a goal (more, or less, is better); "X" skips.
import glob, math, os, random, sys
from types import SimpleNamespace as o

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))      # src/ holds lib and data
from lib import cli, csv, same
from data import Sym, Tbl, clone, distx, disty, mid, sd, win
from strategies import HOWS

the = o(file=os.path.join(HERE, "../../etc/data/auto93.csv"),
        seed=1, init=4, budget=45,  # labels: at random first; in all
        check=5,                     # test rows labelled, at the end
        how="adapt", vs="rand",      # the two strategies, for --duel
        repeats=20)                  # seeds, for --compare and --duel

# -- bayes : how much does a row look like the rows of a table? -----------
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

# -- active : label few rows; then test the model on rows held out --------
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

def trial(tbl, how, seed=1, init=4, budget=45):
  "One seed: learn on half the rows. Yields each step, with the test rows."
  random.seed(seed); rows = tbl.rows[:]; random.shuffle(rows)
  half = len(rows) // 2
  for s in active(tbl, rows[:half], HOWS[how], init, budget):
    s.test = rows[half:half + 1000]; yield s

def trials(tbl, how, seed=1, repeats=20, init=4, budget=45, check=5):
  "Many trials, on seed, seed + 1, ...: the win of each one's best row."
  w, out = win(tbl), []
  for j in range(repeats):
    *_, s = trial(tbl, how, seed + j, init, budget)
    out += [w(holdout(tbl, s.done, s.test, check))]
  return out

def mean(xs): return sum(xs) / len(xs)

def files(file):
  "The csv files beside `file` whose first line names a goal."
  def goals(f):
    with open(f) as s: names = s.readline().strip().split(",")
    return any(name[-1:] in ["+", "-"] for name in names)
  there = os.path.join(os.path.dirname(file), "*.csv")
  return [f for f in sorted(glob.glob(there)) if goals(f)]

# -- duel : two strategies, the same rows, label by label -----------------
def Duel(file, hows, seed=1, init=4, budget=45, check=5):
  "Two strategies: their runs now; each one's win on every seed so far."
  tbl = Tbl(csv(file))
  return deal(o(tbl=tbl, win=win(tbl), hows=hows, wins=[[], []],
                base=[mid(col) for col in tbl.cols.all],   # a baseline
                seed=seed, init=init, budget=budget, check=check))

def deal(d):
  "Both start a run on d.seed: the same rows, the same first labels."
  d.runs = [trial(d.tbl, how, d.seed, d.init, d.budget) for how in d.hows]
  return look(d)

def look(d):
  "Each run's next step; and the best test row its labels now find."
  d.now = [next(run) for run in d.runs]
  for s in d.now: s.found = holdout(d.tbl, s.done, s.test, d.check)
  return d

def more(d):
  "A label for each run. Budget spent: log both wins; deal a new seed."
  if d.now[0].next: return look(d)
  for wins, s in zip(d.wins, d.now): wins += [d.win(s.found)]
  d.seed += 1
  return deal(d)

def verdict(hows, wins):
  "'same' if the two lists of wins cannot be told apart; else the better."
  a, b = wins
  if not a or same(a, b): return "same"
  return hows[mean(a) < mean(b)]

# -- eg : commands: --x runs eg_x (see lib.py) ----------------------------
def eg_files():
  "the data sets beside -file that have goals"
  for f in files(the.file): print(" ", f)
  assert files(the.file)

def eg_compare():
  "every strategy, -repeats seeds: the hold-out win after -budget labels"
  tbl = Tbl(csv(the.file))
  print(f"  {'how':8} {'mean':>4}   every win, sorted")
  for how in HOWS:
    wins = sorted(trials(tbl, how, the.seed, the.repeats, the.init,
                         the.budget, the.check))
    print(f"  {how:8} {mean(wins):4.0f}  ", *map(round, wins))
    assert wins[-1] <= 100

def eg_duel():
  "-how against -vs, -repeats seeds: is one better, or are they the same?"
  hows, tbl = [the.how, the.vs], Tbl(csv(the.file))
  wins = [trials(tbl, how, the.seed, the.repeats, the.init, the.budget,
                 the.check) for how in hows]
  for how, ws in zip(hows, wins):
    print(f"  {how:8} {mean(ws):4.0f}  ", *sorted(map(round, ws)))
  print("  verdict:", verdict(hows, wins))
  assert verdict(hows, wins) in ["same", *hows]

def eg_watch():
  "one run of -how and of -vs: after each label, the win of the best found"
  d = Duel(the.file, [the.how, the.vs], the.seed, the.init, the.budget,
           the.check)
  print(f"  labels {the.how:>8} {the.vs:>8}")
  while not d.wins[0]:
    print(f"  {len(d.now[0].done):6}",
          *(f"{d.win(s.found):8.0f}" for s in d.now))
    more(d)
  assert [len(ws) for ws in d.wins] == [1, 1]

def eg_tui():
  "the screen: watch two strategies label; see which is better"
  import activetui; activetui.start(sys.modules[__name__])

def eg_all():
  "run every test"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k not in ("eg_all", "eg_tui"):
      print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
