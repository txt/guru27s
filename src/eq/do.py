# do.py : run functions that might fail, looking for what works best.
# Calling a @do function does not run it. It makes a step, for later.
# When run, a step gets a working memory (wm), then returns what is next:
#   None       nothing
#   step       do this
#   (a,b,..)   do all of these, in order
#   [a,b,..]   do any one of these
# If ok(test) fails, go back to the last choice and pick again.
#   many       many ways to do one step
#   worlds     all the largest sets of steps that fit together
#   best       the set of steps that fit together and pay the most
import copy, random
from collections import Counter

class Fail(Exception): pass

def ok(test):
  "Carry on, or give up on this try."
  if not test: raise Fail

class Step:
  def __init__(i, fun, args):
    i.fun, i.args, i.id = fun, args, f"{fun.__name__}{args}"
  def __repr__(i): return i.id

def do(fun): return lambda *args: Step(fun, args)

# -- interpreter ----------------------------------------------------------
def once(step, wm, like=(), fails=100):
  "Do step. Returns wm and the choices made (or None). Prefers like."
  todo, path, wm, back = [step], (), copy.deepcopy(wm), []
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
                    todo[:], path, copy.deepcopy(wm))]
          todo += [s]
          path += (s.id,)
      return wm, path
    except Fail:
      fails -= 1
      if not back or fails <= 0: return None
      rest, todo, path, wm = back.pop()
      todo += [rest]

def many(step, wm={}, n=100):
  "The working memories of the tries, out of n, that worked."
  return [got[0] for _ in range(n) if (got := once(step, wm))]

# -- as much as possible --------------------------------------------------
def most(steps, wm, like=(), fails=100):
  "Do each step that still fits. Returns wm, steps done, choices made."
  done, chose = set(), set()
  for s in steps:
    if got := once(s, wm, like, fails):
      wm = got[0]
      done.add(s.id)
      chose.update(got[1])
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
  top, stale = (-1,), patience
  for _ in range(n):
    if stale >= patience:                               # start afresh
      now, stale, like = -1, 0, ()
      steps = random.sample(steps, len(steps))
      order = steps
    else:
      up = random.choice([s for s in steps if s.id not in done] or steps)
      order = [up] + [s for s in steps if s is not up]
    w, done1, chose = most(order, wm, like)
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
