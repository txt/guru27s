#!/usr/bin/env python3 -B
# core.py : a cache: a few slots, each holding one item, in front of
# something slow. A request for an item in a slot is a hit; any other
# is a miss, and the item is fetched. When every slot is full, a policy
# says which slot gives way to the new item (or that none does: the new
# item is not let in). The cost of a run is its misses.
#   Slot(x, n)                  an item, and what a policy may ask of it:
#                               born (when it came in), used (when last
#                               asked for), uses (how often)
#   caching(policy, trace)      serve a list of requests; yields every step
#   slot(slots, key)            which slot has the least (or most) `key`?
# No policy, and no screen, is in here: see plugins.py and tui.py.
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
import os, sys
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds lib
from lib import cli

the = o(size=8,                      # slots in the cache
        n=200)                       # requests in a run

def Slot(item, n): return o(item=item, born=n, used=n, uses=1)

def slot(slots, key, best=min):
  "Where is the slot with the least (or, if best=max, the most) `key`?"
  def f(i): return getattr(slots[i], key)
  return best(range(len(slots)), key=f)

def caching(policy, trace, size=8):
  "Serve a trace from `size` slots. A step: the slots, the request, hit?"
  slots, misses = [], 0
  for n, x in enumerate(trace, 1):
    at = next((i for i, s in enumerate(slots) if s.item == x), None)
    hit = at is not None
    if hit: slots[at].used = n; slots[at].uses += 1
    else:
      misses += 1                                # room? else ask policy
      at = len(slots) if len(slots) < size else policy(slots, n)
      if at is not None: slots[at:at + 1] = [Slot(x, n)]
    yield o(slots=slots, x=x, at=at, hit=hit, n=n, misses=misses,
            trace=trace,                         # at the end: % missed
            cost=100 * misses / n if n == len(trace) else None)

# -- eg : checks: --x runs eg_x (see lib.py) ------------------------------
def eg_caching():
  "two slots, the first always gives way: 5 of these 6 requests miss"
  def first(slots, n): return 0
  for s in caching(first, [1, 2, 3, 1, 2, 3], 2):
    print(f"  {s.n} ask {s.x}: {'hit ' if s.hit else 'miss'}",
          [t.item for t in s.slots])
  assert s.misses == 5 and round(s.cost) == 83

def eg_shut():
  "a policy may say None: then the new item is not let in"
  def shut(slots, n): return None
  *_, s = caching(shut, [1, 2, 3, 4, 1, 2], 2)
  print(" ", [t.item for t in s.slots], "misses", s.misses)
  assert [t.item for t in s.slots] == [1, 2] and s.misses == 4

def eg_slot():
  "slot finds the oldest, the least used, the latest used"
  *_, s = caching(None, [7, 8, 9, 8, 8, 7], 3)
  print(" ", *(f"{k} {slot(s.slots, k)}" for k in ["born", "uses"]),
        "used(max)", slot(s.slots, "used", max))
  assert [slot(s.slots, "born"), slot(s.slots, "uses"),
          slot(s.slots, "used", max)] == [0, 2, 0]

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
