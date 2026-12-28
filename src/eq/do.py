# do.py : run functions that might fail, looking for what works best.
# Calling a @do function does not run it. It makes a step, for later.
# When run, a step gets a working memory (wm), then returns what is next:
#   None       nothing
#   step       do this
#   (a,b,..)   do all of these, in order
#   [a,b,..]   do any one of these
# If ok(test) fails, go back to the last choice and pick again.
# To change wm, set names: wm[k]=v. Never change a value in place.
#   many       many ways to do one step
#   worlds     all the largest sets of steps that fit together
#   best       the set of steps that fit together and pay the most
import random
from collections import Counter, defaultdict
from collections.abc import Mapping

class Fail(Exception): pass

def ok(test):
  "Carry on, or give up on this try."
  if not test: raise Fail

class Step:
  def __init__(i, fun, args):
    i.fun, i.args, i.id = fun, args, f"{fun.__name__}{args}"
  def __repr__(i): return i.id

def do(fun): return lambda *args: Step(fun, args)

# -- working memory -------------------------------------------------------
GONE, ALL = "<gone>", "<all>"

class Memory(Mapping):
  "A dict that notes what was read (before it was written), and written."
  def __init__(i, now, wrote, seen):
    i.now, i.wrote, i.seen = now, wrote, seen
  def copy(i): return Memory(i.now.copy(), i.wrote.copy(), i.seen)
  def __setitem__(i, k, v): i.now[k] = i.wrote[k] = v
  def __getitem__(i, k):
    if k not in i.wrote: i.seen[k] = i.now.get(k, GONE)
    return i.now[k]
  def __iter__(i): i.seen[ALL] = 1; return iter(i.now)
  def __len__(i):  i.seen[ALL] = 1; return len(i.now)

# -- interpreter ----------------------------------------------------------
def once(step, wm, like=(), fails=100):
  "Returns names read, names written (None if step failed), and choices."
  todo, path, wm, back = [step], (), Memory(dict(wm), {}, {}), []
  while True:
    try:
      while todo:
        x = todo.pop()
        if   isinstance(x, tuple): todo += x[::-1]
        elif isinstance(x, Step):  todo += [x.fun(wm, *x.args)]
        elif isinstance(x, list):
          ok(x)                                # nothing left to pick? fail
          s = random.choices(x, [20 if y.id in like else 1 for y in x])[0]
          back += [([y for y in x if y is not s],
                    todo[:], path, wm.copy())]
          todo += [s]
          path += (s.id,)
      return wm.seen, wm.wrote, path
    except Fail:
      fails -= 1
      if back and fails <= 0: wm.seen[ALL] = 1        # did not try it all
      if not back or fails <= 0: return wm.seen, None, path
      rest, todo, path, wm = back.pop()
      todo += [rest]

def memo(step, wm, like, fails, old):
  "Like once, but may reuse an old result, if what it read is the same."
  olds = [x for x in old[step.id]
          if all(wm.get(k, GONE) == v for k, v in x[0].items())]
  for x in olds:
    if x[1] is None: return x                         # a known dead end
  liked = [20 if all(c in like for c in x[2]) else 1 for x in olds]
  got = random.choices(olds + [None], liked + [1])[0]
  if not got:
    got = once(step, wm, like, fails)
    if ALL not in got[0] and all(got[:2] != x[:2] for x in olds):
      old[step.id] += [got]
  return got

def many(step, wm={}, n=100):
  "The working memories of the tries, out of n, that worked."
  return [wm | wrote for _ in range(n)
          if (wrote := once(step, wm)[1]) is not None]

# -- as much as possible --------------------------------------------------
def most(steps, wm, like=(), fails=100, old=None):
  "Do each step that still fits. Returns wm, steps done, choices made."
  done, chose = set(), set()
  for s in steps:
    _, wrote, path = (once(s, wm, like, fails) if old is None else
                      memo(s, wm, like, fails, old))
    if wrote is not None:
      wm = wm | wrote
      done.add(s.id)
      chose.update(path)
  return wm, frozenset(done), chose

def losers(steps, lost):
  "Shuffle, but what lost most often tends to go first."
  return sorted(steps, reverse=True, key=lambda s:
                random.random() ** (1 / (1 + lost[s.id])**2))

def worlds(groups, wm={}, n=100):
  "{what was done: {name: values seen}}, from n tries. Skips subsets."
  out, lost = {}, Counter()
  for _ in range(n):
    steps = [s for g in groups for s in losers(g, lost)]
    w, done, _ = most(steps, wm, fails=1000)
    lost.update({s.id for s in steps} - done)
    seen = out[done] = out.get(done, {})
    for k, v in w.items(): seen[k] = seen.get(k, set()) | {v}
  return {d: seen for d, seen in out.items()
          if not any(d < d1 for d1 in out)}

def best(steps, pay, wm={}, n=512, patience=20):
  "Climb: redo the last try, but with something it gave up done first."
  top, stale, old = (-1,), patience, defaultdict(list)
  for _ in range(n):
    if stale >= patience:                               # start afresh
      now, stale, like = -1, 0, ()
      steps = random.sample(steps, len(steps))
      order = steps
    else:
      up = random.choice([s for s in steps if s.id not in done] or steps)
      order = [up] + [s for s in steps if s is not up]
    w, done1, chose = most(order, wm, like, old=old)
    new = sum(pay(s) for s in steps if s.id in done1)
    stale = 0 if new > now else stale + 1
    if new >= now: now, steps, done, like = new, order, done1, chose
    if new > top[0]: top = new, w, done1
  return top

# -- main -----------------------------------------------------------------
if __name__ == "__main__":
  NEAR = dict(wa="nt sa", nt="wa sa q", sa="wa nt q nsw v",
              q="nt sa nsw", nsw="q sa v", v="sa nsw", tas="")

  @do
  def australia(wm): return tuple(color(state) for state in NEAR)

  @do
  def color(wm, state):
    return [paint(state, c) for c in ("red", "green", "blue")]

  @do
  def paint(wm, state, c):
    ok(all(wm.get(other) != c for other in NEAR[state].split()))
    wm[state] = c

  for wm in many(australia(), n=3): print(wm)
