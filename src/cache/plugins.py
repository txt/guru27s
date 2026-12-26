#!/usr/bin/env python3 -B
# plugins.py : what the cache duel races. HOWS: policies. When the cache
# is full and a request misses, a policy gets the slots, and n (how many
# requests so far); it returns which slot gives way, or None (the new
# item is not let in). See core.py for what a slot knows. `dial` has
# one number, w, that slides it from lfu to lru; `bandit` learns where
# to set w (its memory is one dict, so do not duel it with itself). TRACES:
# kinds of request; each makes a list of n of them. To add one: write the
# function; add it to its dict. Any magic number in here is a setting
# in `the`. A duel serves the same trace by two policies, seed after
# seed, and asks: does one miss less, or are they the same?
#   python3 plugins.py -h            every command and setting
#   python3 plugins.py --grid        every trace, every policy
#   python3 plugins.py --duel        -how against -vs: same, or fewer?
#   python3 plugins.py --tui         the duel, as a screen (tui.py)
import random
from core import caching, slot, the             # core finds src/ for us
from lib import cli
from duel import Task, commands

vars(the).update(                    # to core's settings, add ours
  seed=1, repeats=20,                # the first seed; seeds in a round
  trace="hot",                       # which of TRACES to serve
  how="lru", vs="reservoir",         # the two policies: A and B
  items=32,                          # how many different items there are
  skew=3,                            # hot: bigger = fewer, hotter items
  extra=1,                           # loop: its length, over the cache's
  phases=4,                          # phases: how often what is hot moves
  w=.5,                              # dial: 1 = like lru, 0 = like lfu
  arms=5,                            # bandit: settings of w it may pick
  explore=.1)                        # bandit: how often it picks at random

# -- hows : which slot gives way? -----------------------------------------
def fifo(slots, n): return slot(slots, "born")           # first in
def lru(slots, n):  return slot(slots, "used")           # longest unused
def mru(slots, n):  return slot(slots, "used", max)      # latest used
def lfu(slots, n):  return slot(slots, "uses")           # least used
def rand(slots, n): return random.randrange(len(slots))
def reservoir(slots, n):
  "Let the new item in with chance len(cache) / n; out goes a random one."
  if random.random() < len(slots) / n: return rand(slots, n)

def dial(slots, n, w=None):
  "Out goes the slot longest unused (w=1), or least used (w=0); or a mix."
  w = the.w if w is None else w
  most = max(s.uses for s in slots)
  def score(i):
    return w * slots[i].used / n + (1 - w) * slots[i].uses / most
  return min(range(len(slots)), key=score)

def bandit(slots, n, m=dict(n=0, w=None, got={})):
  "Turn dial's w to the setting whose picks were followed by most hits."
  if n <= m["n"]: m.update(w=None, got={})       # a new run: forget all
  if m["w"] is not None:                         # credit the last pick
    pulls, hits = m["got"].get(m["w"], (0, 0))
    m["got"][m["w"]] = pulls + 1, hits + n - m["n"] - 1
  def mean(w):
    pulls, hits = m["got"].get(w, (0, 0))
    return hits / pulls if pulls else 1e32       # untried: try it first
  ws = [j / (the.arms - 1) for j in range(the.arms)]     # 0, .25, ... 1
  w = max(ws, key=mean)
  if random.random() < the.explore: w = random.choice(ws)
  m.update(n=n, w=w)                             # m lives between calls
  return dial(slots, n, w)

HOWS = {f.__name__: f for f in [fifo, lru, mru, lfu, rand, reservoir,
                                dial, bandit]}

# -- traces : n requests, of some kind ------------------------------------
def uniform(n):
  "Every item is as likely as any other: no policy can do much."
  return [random.randrange(the.items) for _ in range(n)]

def hot(n):
  "A few items get most of the requests."
  return [int(the.items * random.random() ** the.skew) for _ in range(n)]

def loop(n):
  "Round and round a loop that is just too big for the cache."
  return [j % (the.size + the.extra) for j in range(n)]

def phases(n):
  "A few hot items; but which items are hot moves, now and then."
  per, jump = n // the.phases + 1, the.items // the.phases
  return [(x + j // per * jump) % the.items for j, x in enumerate(hot(n))]

def scan(n):
  "Hot items; now and then, a run of items never asked for again."
  out, new = [], the.items
  while len(out) < n:
    out += hot(3 * the.size) + list(range(new, new + the.size))
    new += the.size
  return out[:n]

def mixed(n):
  "Now hot items, now a loop: no one policy suits both."
  per, a, b = n // the.phases + 1, hot(n), loop(n)
  return [(a, b)[j // per % 2][j] for j in range(n)]

TRACES = {f.__name__: f for f in [hot, uniform, loop, phases, scan,
                                  mixed]}

# -- task : what the duel runs --------------------------------------------
def Cache():
  "Serve -n requests of -trace from -size slots. Cost: % that miss."
  def trial(how, seed):
    random.seed(seed)
    yield from caching(HOWS[how], TRACES[the.trace](the.n), the.size)
  def say(s):
    return (f"{s.n:5} ask {s.x:3} {'hit ' if s.hit else 'MISS'} "
            f"[{' '.join(f'{t.item:3}' for t in s.slots)}]"
            f"  misses {s.misses}")
  return Task(HOWS, dict(trace=list(TRACES)), trial=trial, say=say,
              up=False, won="MISSES LESS", lo=0, hi=100,
              hz=5, top=40960,
              note="cost: % of requests that miss; fewer is better")

def main(): cli(the, commands(the, Cache))

if __name__ == "__main__": main()
