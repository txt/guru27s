#!/usr/bin/env python3 -B
# plugins.py : what the active learning duel races. HOWS: ways to pick
# the next row to label. Each scores an unlabelled row from b and r (how
# much it looks like the best, and the rest, of the labelled rows) and q
# (the share of the budget not yet spent: 1 at the start, 0 at the end).
# The top score is labelled next (see core.py). To add one: write the
# function; add it to HOWS. Any magic number in here is a setting in
# `the`. A duel runs two of them on the same rows, seed after seed, and
# asks: is one better, or are they the same? A run's cost is the win of
# the best row it finds in the rows held out (100 = as good as the best
# row there is, 0 = an average row).
#   python3 plugins.py -h            every command and setting
#   python3 plugins.py --compare     every strategy, many seeds
#   python3 plugins.py --duel        -how against -vs: same, or better?
#   python3 plugins.py --tui         the duel, as a screen (tui.py)
import os, random
from core import files, holdout, the, trial     # core finds src/ for us
from lib import cli, csv
from data import Tbl, mid, win
from duel import Task, commands

vars(the).update(                    # to core's settings, add ours
  seed=1, repeats=20,                # the first seed; seeds in a round
  how="adapt", vs="rand",            # the two strategies: A and B
  ucb=2,                             # ucb: how much to add for doubt
  ts=10)                             # ts: bigger = less random

# -- hows -----------------------------------------------------------------
def adapt(b, r, q):   return (b + r * q) / abs(b * q - r + 1e-300)
def exploit(b, r, q): return b / (r + 1e-300)            # adapt, q = 0
def explore(b, r, q): return (b + r) / abs(b - r + 1e-300)      # q = 1
def b2(b, r, q):      return b * b / (b + r + 1e-300)
def best(b, r, q):    return b
def rest(b, r, q):    return r                           # a control
def rminusb(b, r, q): return r - b                       # a control
def rand(b, r, q):    return random.random()             # a control
def tpe(b, r, q):     return b / (r + 1e-300)            # = exploit
def pi(b, r, q):      return b / (b + r + 1e-300)
def ucb(b, r, q):
  p = pi(b, r, q); return p + the.ucb * (p * (1 - p)) ** .5
def ts(b, r, q):
  p, k = pi(b, r, q), the.ts
  return random.betavariate(1 + k * p, 1 + k * (1 - p))

HOWS = {f.__name__: f for f in [adapt, exploit, explore, b2, best, rest,
                                rminusb, rand, tpe, pi, ucb, ts]}

# -- task : what the duel runs --------------------------------------------
def Active():
  "Label -budget rows of -data. Cost: the win of the best row found."
  tbl = Tbl(csv(os.path.join(the.dir, the.data + ".csv"))); w = win(tbl)
  def found(s):
    "The best row that a step's labels find in the rows held out."
    s.found = s.found or holdout(tbl, s.done, s.test, the.check)
    return s.found
  def steps(how, seed):
    for s in trial(tbl, HOWS[how], seed, the.init, the.budget):
      s.found = None
      s.cost = None if s.next else w(found(s))   # budget spent: done
      yield s
  def say(s): return f"{len(s.done):6} labels  win {w(found(s)):4.0f}"
  return Task(HOWS, dict(data=files(the.dir)), trial=steps, say=say,
              tbl=tbl, win=w, found=found,
              base=[mid(col) for col in tbl.cols.all],   # a baseline
              up=True, won="is BETTER", lo=-1e32, hi=100.001,
              hz=5, top=320,
              note="cost: win: 100 = best row there is, 0 = average")

def main(): cli(the, commands(the, Active))

if __name__ == "__main__": main()
