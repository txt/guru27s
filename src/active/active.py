#!/usr/bin/env python3 -B
# active.py : active learning: when labels cost, ask for few. Sort the
# labelled rows: the top sqrt(n) are "best", the others "rest". Let a
# Bayes classifier say how much an unlabelled row looks like each
# (b, r); label the row some strategy (-how) scores highest. Repeat.
# Each strategy is one small file in strategies/ (see its _README.md).
#   python3 active.py -h              every command and setting
#   python3 active.py --list          the strategies
#   python3 active.py --run           one strategy, label by label
#   python3 active.py --compare       every strategy, many seeds
#   python3 active.py --tui           the screen (activetui.py)
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "+" or "-" is a goal (more, or less, is better); "X" skips.
import glob, math, os, random, sys
from functools import partial
from operator import itemgetter
from types import SimpleNamespace as o

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))      # src/ holds lib and data
from lib import cli, csv
from data import Sym, Tbl, clone, disty, sd

the = o(file=os.path.join(HERE, "../../etc/data/auto93.csv"),
        seed=1, start=4, budget=20,  # labels: at random first; in all
        how="adapt", repeats=20,     # the strategy; runs, for --compare
        editor=os.environ.get("EDITOR") or "nano")     # for the screen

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
    if row[at] != "?": out *= like(tbl.cols.all[at], row[at], prior) or 1
  return out

# -- active : score the unlabelled rows; label the top one ----------------
def path(how): return os.path.join(HERE, "strategies", how + ".py")

def hows():
  "The strategies' names: the files in strategies/ (a leading _ hides)."
  return sorted(os.path.basename(f)[:-3] for f in glob.glob(path("[!_]*")))

def load(how):
  "One strategy, from its file: its docstring, and its score(b, r, q)."
  f, names = path(how), {}
  exec(compile(open(f).read(), f, "exec"), names)
  return o(doc=names.get("__doc__"), score=names["score"])

def Lab(file, seed=1, start=4, budget=20, how="adapt"):
  "A new run: every row unlabelled, bar `start` of them picked at random."
  random.seed(seed); tbl = Tbl(csv(file)); rows = tbl.rows[:]
  ds = [disty(tbl, r) for r in rows]; random.shuffle(rows)
  return note(o(tbl=tbl, how=how, score=load(how).score,
                budget=budget, wins=[],
                lo=min(ds), mu=sum(ds) / len(ds),          # for win()
                done=rows[:start], todo=rows[start:]))

def note(m):
  "After any label: redo best, rest and the bets; log the win so far."
  m.lab = clone(m.tbl, m.done)                   # all we know about y
  rows = sorted(m.done, key=partial(disty, m.lab))
  n = round(len(rows) ** .5)
  m.best, m.rest = clone(m.tbl, rows[:n]), clone(m.tbl, rows[n:])
  q = max(0, 1 - len(rows) / m.budget)           # labels left, 1 to 0
  m.bets = []
  for row in m.todo:
    b, r = likes(m.best, row, len(rows)), likes(m.rest, row, len(rows))
    m.bets += [(m.score(b, r, q), b, r, row)]
  m.bets.sort(key=itemgetter(0), reverse=True)
  m.wins += [win(m, rows[0])]                    # for show: uses every y
  return m

def win(m, row):
  "100 = as good as the best row there is, 0 = an average row."
  return 100 * (m.mu - disty(m.tbl, row)) / (m.mu - m.lo + 1e-32)

def label(m, row=None):
  "Buy one label: the top bet's, or that of the row asked for."
  if m.todo:
    row = row or m.bets[0][3]
    m.todo.remove(row); m.done += [row]; note(m)
  return m

def switch(m, how):
  "Change strategy mid-run: the bets are re-scored at once."
  m.how, m.score = how, load(how).score; m.wins.pop(); return note(m)

def go(m):
  "Keep buying the top bet's label until the budget is spent."
  while len(m.done) < m.budget and m.todo: label(m)
  return m

# -- eg : commands: --x runs eg_x (see lib.py) ----------------------------
def eg_list():
  "the strategies (the files in strategies/), and what each does"
  for how in hows(): print(f"  {how:8} {load(how).doc}")
  assert the.how in hows()

def eg_run():
  "label up to -budget rows by -how: each bet's score, the win so far"
  m = Lab(the.file, the.seed, the.start, the.budget, the.how)
  print(f"  {'labels':>6} {'score':>8} {'win':>4}  row")
  while len(m.done) < m.budget and m.todo:
    score, _, _, row = m.bets[0]; label(m, row)
    print(f"  {len(m.done):6} {score:8.3g} {m.wins[-1]:4.0f} ", row)
  assert len(m.done) == min(m.budget, len(m.tbl.rows))

def eg_compare():
  "every strategy, -repeats seeds: the win after -budget labels"
  print(f"  {'how':8} {'median':>6}   every win, sorted")
  for how in hows():
    wins = sorted(round(go(Lab(the.file, seed, the.start, the.budget,
                               how)).wins[-1])
                  for seed in range(the.repeats))
    print(f"  {how:8} {wins[len(wins) // 2]:6}  ", *wins)
    assert wins[-1] <= 100

def eg_tui():
  "the screen: watch it bet, label its pick or yours, switch strategy"
  import activetui; activetui.start(sys.modules[__name__])

def eg_all():
  "run every test"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k not in ("eg_all", "eg_tui"):
      print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
