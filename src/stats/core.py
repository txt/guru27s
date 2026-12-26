#!/usr/bin/env python3 -B
# core.py : numbers, and when two lists of them are the same. How to
# draw a bell curve; the tests; their default settings. After ezr.lua.
#   irwinHall(k)      a random number: mean 0, sd 1, from k uniform ones
#   bell(n, mid, sd)  n of those, around mid
#   hist(vs, bins, lo, hi)   counts of vs, in equal slots
#   bchop(a, v)       binary chop: how many of sorted list a are <= v
#   spread(xs)        the sd of a sorted list
#   cohen(xs, ys)     true if the medians are only a few sds apart
#   cliffs(xs, ys)    Cliff's delta, 0..1: how one-sided is x > y?
#   ks(xs, ys)        Kolmogorov-Smirnov: widest gap between two cdfs
#   same(xs, ys)      true if cohen says so, or cliffs and ks both small
# All but `same` need sorted lists; `same` sorts its own. Every duel's
# verdict is `same` (see ../duel.py). No named test or distribution,
# and no screen, is in here: see plugins.py and tui.py.
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
import os, random, sys
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds lib
from lib import cli, mean

the = o(cohen=.35,                   # medians fewer sds apart: a small gap
        cliff=.195,                  # a Cliff's delta under this is small
        conf=1.36,                   # a KS gap under this may be chance
        k=12)                        # bell curves: sum k random numbers

# -- draw : numbers from a bell curve, home grown -------------------------
def irwinHall(k=12):
  "The sum of k random numbers, moved and scaled to mean 0, sd 1."
  return (sum(random.random() for _ in range(k)) - k / 2) / (k / 12) ** .5

def bell(n, mid=0, sd=1, k=12):
  "n numbers around mid: nearer a bell the bigger k (12 is the classic)."
  return [mid + sd * irwinHall(k) for _ in range(n)]

def hist(vs, bins, lo, hi):
  "How many of vs fall in each of `bins` equal slots from lo to hi."
  out = [0] * bins
  for v in vs:
    out[max(0, min(bins - 1, int(bins * (v - lo) / (hi - lo))))] += 1
  return out

# -- same : are two lists of numbers the same? ----------------------------
def bchop(a, v, strict=False):
  "Binary chop: how many of sorted list a are <= v (< v, if strict)."
  lo, hi = 0, len(a)
  while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] > v or strict and a[mid] == v: hi = mid
    else: lo = mid + 1
  return lo

def spread(xs):
  "Sd of a sorted list: its 10th to 90th percentile is 2.56 sds."
  return (xs[int(.9 * len(xs))] - xs[int(.1 * len(xs))]) / 2.56

def cohen(xs, ys, small=.35):
  "True if the medians of two sorted lists are under `small` sds apart."
  gap = abs(xs[len(xs) // 2] - ys[len(ys) // 2])
  return gap <= small * (spread(xs) + spread(ys)) / 2

def cliffs(xs, ys):
  "Cliff's delta, 0..1, of two sorted lists: how one-sided is x > y?"
  below = sum(bchop(ys, x, True) for x in xs)    # pairs where y < x
  above = sum(len(ys) - bchop(ys, x) for x in xs)        # where y > x
  return abs(below - above) / (len(xs) * len(ys))

def ks(xs, ys):
  "Kolmogorov-Smirnov, of two sorted lists: widest gap between their cdfs."
  n, m = len(xs), len(ys)
  gap = max(abs(bchop(xs, v) / n - bchop(ys, v) / m) for v in xs + ys)
  return gap / ((n + m) / (n * m)) ** .5         # over 1.36: 95% sure

def same(xs, ys, small=.35, cliff=.195, conf=1.36):
  "True if cohen says so; or if cliffs and ks are both small."
  xs, ys = sorted(xs), sorted(ys)
  return (cohen(xs, ys, small) or
          cliffs(xs, ys) <= cliff and ks(xs, ys) <= conf)

# -- eg : checks: --x runs eg_x (see lib.py) ------------------------------
def eg_bell():
  "whatever k, a bell has the mean and sd asked for; its ends differ"
  for k in [1, 3, 5, the.k]:
    random.seed(1); xs = sorted(bell(10000, 50, 10, k))
    print(f"  k={k:2}  mean {mean(xs):5.2f}  sd {spread(xs):5.2f}"
          f"  from {xs[0]:5.1f} to {xs[-1]:5.1f}")
    assert abs(mean(xs) - 50) < .5 and 8 < spread(xs) < 12

def eg_bchop():
  "bchop counts the items at or under (or, if strict, under) a value"
  xs = [1, 2, 2, 3, 4]
  print(" ", xs, [bchop(xs, v) for v in range(6)])
  assert [bchop(xs, v) for v in [0, 1, 2, 5]] == [0, 1, 3, 5]
  assert bchop(xs, 2, True) == 1 and bchop(xs, 3, True) == 3

def eg_cliffs():
  "cliffs, by binary chop, agrees with counting every pair"
  random.seed(1)
  xs = sorted(random.random() for _ in range(60))
  ys = sorted(random.random() + .2 for _ in range(50))
  slow = sum((x > y) - (x < y) for x in xs for y in ys)
  print(f"  cliffs {cliffs(xs, ys):.3f}  ks {ks(xs, ys):.3f}")
  assert abs(cliffs(xs, ys) - abs(slow) / (60 * 50)) < 1e-12

def eg_same():
  "a list is the same as a slightly noisy copy; not as a shifted copy"
  random.seed(1)
  xs = [random.random() for _ in range(100)]
  near = [x + random.random() / 100 for x in xs]
  far = [x + .5 for x in xs]
  args = the.cohen, the.cliff, the.conf
  print("  near:", same(xs, near, *args), " far:", same(xs, far, *args))
  assert same(xs, near, *args) and not same(xs, far, *args)

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
