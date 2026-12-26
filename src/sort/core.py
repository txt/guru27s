#!/usr/bin/env python3 -B
# core.py : sorting, with a price. A sorter is a generator: just before
# it compares two items of a list it yields where they are (i, j). So
# anyone can count its compares (its cost), or draw them.
#   sorting(sorter, a)   run a sorter on list a; yields every step
#   spark(a)             a list as one line of bars
# No sorter, and no screen, is in here: see plugins.py and tui.py.
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
import os, sys
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds lib
from lib import cli

the = o(n=48)                        # how many items to sort

def sorting(sorter, a):
  "Sort list a. A step: the list, the next pair, the compares so far."
  n = 0
  for pair in sorter(a):
    yield o(a=a, pair=pair, n=n, cost=None); n += 1
  assert a == sorted(a), sorter.__name__ + " did not sort"
  yield o(a=a, pair=None, n=n, cost=n)           # done: no next pair

def spark(a):
  "A list as one line of bars."
  return "".join("▁▂▃▄▅▆▇█"[min(7, 8 * (v - 1) // len(a))] for v in a)

# -- eg : checks: --x runs eg_x (see lib.py) ------------------------------
def eg_sorting():
  "a five-line sorter: its last step holds the sorted list, and its cost"
  def gnome(a):
    i = 0
    while i < len(a) - 1:
      yield i, i + 1
      if a[i] <= a[i + 1]: i += 1
      else: a[i], a[i + 1] = a[i + 1], a[i]; i = max(0, i - 1)
  for s in sorting(gnome, [3, 1, 2]): print(" ", s.n, s.a, s.pair)
  assert s.a == [1, 2, 3] and s.cost == 5

def eg_spark():
  "small items are short bars"
  print(" ", spark(list(range(1, the.n + 1))))
  assert spark([1, 8]) == "▁█"

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
