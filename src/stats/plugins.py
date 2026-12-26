#!/usr/bin/env python3 -B
# plugins.py : what the stats duel races. SAMES: tests that take two
# samples (sorted lists of numbers) and say True if they are the same.
# DISTS: kinds of sample; each makes n numbers, from core.py's bell
# curve (all but `shifted` and `nudged` have the same middle; most
# differ in spread or shape). To add one: write the function; add it to
# its dict. A duel puts the same samples to two tests, seed after seed.
# A run's cost is 100 if the test says "different", so a mean is how
# often (%) it says so. If -x and -y are one distribution, each
# "different" is a false alarm; if not, each "same" is a miss.
#   python3 plugins.py -h            every command and setting
#   python3 plugins.py --grid        -x against every shape, every test
#   python3 plugins.py --duel        -how against -vs, on -x and -y
#   python3 plugins.py --tui         the duel, as a screen (tui.py)
import math, random
from types import SimpleNamespace as o
import core                                     # core finds src/ for us
from core import spread, the
from lib import cli, mean
from duel import Task, commands

vars(the).update(                    # to core's settings, add ours
  seed=1, repeats=20,                # the first seed; seeds in a round
  n=512,                             # numbers in each sample
  x="ih12", y="shifted",             # the two distributions
  how="cliffs", vs="cohen",          # the two tests: A and B
  mid=50, sd=10)                     # the samples' middle, and spread

# -- sames : are these two (sorted) samples the same? ---------------------
def less(xs, ys):
  "Compare the means, and nothing else: any gap at all is a difference."
  return mean(xs) == mean(ys)

def cohen(xs, ys):  return core.cohen(xs, ys, the.cohen)
def cliffs(xs, ys): return core.cliffs(xs, ys) <= the.cliff
def ks(xs, ys):     return core.ks(xs, ys) <= the.conf
def same(xs, ys):
  return core.same(xs, ys, the.cohen, the.cliff, the.conf)

SAMES = {f.__name__: f for f in [less, cohen, cliffs, ks, same]}

# -- dists : n numbers, of some shape -------------------------------------
def bell(n, mid, sd, k=None): return core.bell(n, mid, sd, k or the.k)

def ih1(n):     return bell(n, the.mid, the.sd, 1)      # flat
def ih3(n):     return bell(n, the.mid, the.sd, 3)
def ih5(n):     return bell(n, the.mid, the.sd, 5)
def ih12(n):    return bell(n, the.mid, the.sd, 12)     # the classic
def nudged(n):  return bell(n, the.mid + the.sd / 10, the.sd)  # trivially
def shifted(n): return bell(n, the.mid + the.sd, the.sd)
def narrow(n):  return bell(n, the.mid, the.sd / 3)
def broad(n):   return bell(n, the.mid, the.sd * 2)
def twin(n):
  "Two peaks, either side of the middle."
  return (bell(n // 2, the.mid - 1.5 * the.sd, the.sd / 2) +
          bell(n - n // 2, the.mid + 1.5 * the.sd, the.sd / 2))
def skewed(n):
  "A long tail to the right; the same mean and sd as ih12."
  return [the.mid - the.sd - the.sd * math.log(1 - random.random())
          for _ in range(n)]

DISTS = {f.__name__: f for f in [ih1, ih3, ih5, ih12, nudged, shifted,
                                 narrow, broad, twin, skewed]}

# -- task : what the duel runs --------------------------------------------
def Stats():
  "-n numbers from -x, and from -y. Cost: 100 if the test says different."
  def trial(how, seed):
    random.seed(seed)
    xs, ys = sorted(DISTS[the.x](the.n)), sorted(DISTS[the.y](the.n))
    yield o(xs=xs, ys=ys, cost=100 * (not SAMES[how](xs, ys)))
  def say(s):
    return "  ".join(f"mean {mean(vs):5.1f}, sd {spread(vs):4.1f}"
                     for vs in (s.xs, s.ys)) + "  " + (
                       "DIFFERENT" if s.cost else "same")
  names = list(DISTS)
  return Task(SAMES, dict(x=names, y=names), trial=trial, say=say,
              up=True, won="says DIFFERENT more often", lo=0, hi=100,
              hz=2, top=5120,
              note=("truth: X = Y: each 'different' is a false alarm"
                    if the.x == the.y else
                    "truth: X and Y differ: each 'same' is a miss"))

def main(): cli(the, commands(the, Stats))

if __name__ == "__main__": main()
