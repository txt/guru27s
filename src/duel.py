# duel.py : what every duel shares. A duel: two methods, the same task,
# seed after seed; then a verdict: are they the same, or is one better?
# A lesson's plugins.py makes the task: an object with
#   trial(how, seed)  a generator of steps; a step's `cost` is None till
#                     the last step, which holds the cost of the run
#   hows, picks       its methods; what can be picked (how, vs, its own)
#   up, won           is a bigger cost better? what to say of the winner
#   lo, hi            the least and most a cost can be
#   say(step)         a step, as a line of text
#   hz, top, note     for the screen: steps a second (first, most); a tip
# Here:
#   Task(hows, picks, ...)     make one
#   Duel(task, hows), more(d)  two methods, step by step
#   trials, verdict            many runs of one method; who won
#   commands(the, make)        the command line that every duel has
from types import SimpleNamespace as o
from lib import mean
from stats.core import same          # src/stats/core.py

def Task(hows, picks, **also):
  "A task: its methods; what can be picked (how, vs, then its own)."
  names = list(hows)
  return o(hows=hows, picks=dict(how=names, vs=names, **picks), **also)

def Duel(task, hows, seed=1):
  "Two methods: their runs now; each one's cost on every seed so far."
  return deal(o(task=task, hows=hows, costs=[[], []], seed=seed))

def deal(d):
  "Both start a run on d.seed: the same task."
  d.runs = [d.task.trial(how, d.seed) for how in d.hows]
  d.now, d.done = [next(run) for run in d.runs], False
  return d

def more(d):
  "A step for each run not yet done; once both are, log their costs."
  if d.done: d.seed += 1; deal(d)    # the last runs were seen: new seed
  else: d.now = [s if s.cost is not None else next(run)
                 for s, run in zip(d.now, d.runs)]
  if all(s.cost is not None for s in d.now):
    for costs, s in zip(d.costs, d.now): costs += [s.cost]
    d.done = True                    # their last steps stay, to be seen
  return d

def trials(task, how, seed=1, repeats=20):
  "Many runs, on seed, seed + 1, ...: the cost of each."
  out = []
  for j in range(repeats):
    for s in task.trial(how, seed + j): pass
    out += [s.cost]
  return out

def verdict(task, costs):
  "'same' if two lists of costs cannot be told apart; else 'A' or 'B'."
  a, b = costs
  if not a or same(a, b): return "same"
  return "AB"[(mean(a) < mean(b)) == task.up]

# -- commands : --x runs eg_x (see lib.py) --------------------------------
def commands(the, make):
  "Every duel's commands. `make` makes the task that `the` asks for."
  def eg_picks():
    "what -how, -vs and the lesson's own choices can be"
    for key, names in make().picks.items(): print(f"  -{key:6}", *names)

  def eg_compare():
    "every method, -repeats seeds: its mean cost; then each cost, sorted"
    t = make()
    for how in t.hows:
      costs = sorted(trials(t, how, the.seed, the.repeats))
      print(f"  {how:8} {mean(costs):6.0f}  ", *map(round, costs))
      assert t.lo <= costs[0] and costs[-1] <= t.hi

  def eg_grid():
    "each choice of the lesson's last setting, by every method: means"
    key = list(make().picks)[-1]; was = getattr(the, key)
    print(f"  {'-' + key:12}", *(f"{how:>8}" for how in make().hows))
    for v in make().picks[key]:
      setattr(the, key, v); t = make()
      print(f"  {v:12}", *(
        f"{mean(trials(t, how, the.seed, the.repeats)):8.0f}"
        for how in t.hows))
    setattr(the, key, was)

  def eg_duel():
    "-how against -vs, -repeats seeds: the same, or is one better?"
    t, hows = make(), [the.how, the.vs]
    costs = [trials(t, how, the.seed, the.repeats) for how in hows]
    for how, cs in zip(hows, costs):
      print(f"  {how:8} {mean(cs):6.0f}  ", *sorted(map(round, cs)))
    v = verdict(t, costs)
    print("  verdict:",
          v if v == "same" else f"{hows['AB'.index(v)]} {t.won}")
    assert v in ["same", "A", "B"]

  def eg_watch():
    "one run of -how beside -vs, on -seed: about 20 of -how's steps"
    t = make(); d = Duel(t, [the.how, the.vs], the.seed)
    lines = [t.say(d.now[0])]
    while not d.done:
      more(d)
      if lines[-1] != (line := t.say(d.now[0])): lines += [line]
    for line in lines[:-1][::max(1, len(lines) // 20)] + lines[-1:]:
      print(" ", line)
    assert [len(costs) for costs in d.costs] == [1, 1]

  def eg_tui():
    "the screen: watch A and B run; see who wins"
    import tui; tui.start(the, make)     # the lesson's own tui.py

  def eg_all():
    "run --picks, --compare, --duel and --watch"
    for f in [eg_picks, eg_compare, eg_duel, eg_watch]:
      print("#", f.__name__[3:]); f()

  return {f.__name__: f for f in [eg_picks, eg_compare, eg_grid, eg_duel,
                                  eg_watch, eg_tui, eg_all]}
