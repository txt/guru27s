#!/usr/bin/env python3 -B
# core.py : models made of nudges. Say what you have: some drivers (each
# with the ratings it may take) and, for each goal, which drivers push
# it up or down, and how: by multiplying it (lin), or by bending the
# power on the model's size (exp). That list is the model:
#   goal  = a * size^(b + .01 * sum(exp nudges)) * product(1 + lin nudges)
#   nudge = m * (rating - pivot)
# A goal may sum several such parts. Know more (say, which drivers are
# risky together)? Add it as one more goal: any function of the ratings.
# No one knows a, b, or any slope m: only a range for each. So nothing
# here gives one answer: a run picks a project from its ranges, guesses
# every unknown from its range, and scores it. Many runs show what
# could happen.
#   lin(names, lo, hi)   these drivers multiply a goal; slope in lo..hi
#   exp(names, lo, hi)   these drivers bend the power; slope in lo..hi
#   Part(nudges, base, power)   one formula; a in base; b tied to a
#   Model                a class: subclass it to make a model
#   risky(pairs, x)      a score for drivers that are bad together
#   run(model, proj)     one run;  runs(model, proj, n)  many
#   row(k, runs, span)   many runs as one report line; d2h scores all
#                        goals at once (0 = best); line(row) is its text
# No model with a name is in here: see plugins.py (and tui.py).
#   python3 core.py -h       the settings, and this file's checks
#   python3 core.py --all    run every check
import os, random, sys
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds lib
from lib import cli

the = o(seed=1,                      # random number seed
        n=1000)                      # runs in a simulation

some = random.uniform

# -- model : what a model is made of --------------------------------------
def lohi(names, lo, hi): return {k: (lo, hi) for k in names.split()}

def lin(names, lo, hi, pivot=3):
  "These multiply a goal by 1 + m * (rating - pivot); m is in lo..hi."
  return [(k, "*", pivot, lo, hi) for k in names.split()]

def exp(names, lo, hi, pivot=6):
  "These add .01 * m * (rating - pivot) to the power; m is in lo..hi."
  return [(k, "^", pivot, lo, hi) for k in names.split()]

def Part(nudges, base=(1, 1), power=(1, 1)):
  "base: the range of a. power: b when a is least, then when a is most."
  return o(nudges=nudges, base=base, power=power)

class Model:
  "A model. To make one: subclass this, and say some of what follows."
  drivers  = {}                      # driver -> the ratings it may take
  goals    = {}                      # goal -> its Parts
  pairs    = ()                      # drivers bad together: see risky
  unit     = "size"                  # the driver that says how big
  usual    = dict(scale=(100, 100))  # ranges, when a project is silent
  projects = {}                      # name -> ranges of some drivers
  changes  = {}                      # name -> ranges to force on those
  def size(i, x): return x[i.unit] * x["scale"] / 100
  def also(i, x):
    "More goals, got some other way. Here: risk, if there are pairs."
    return dict(risk=risky(i.pairs, x)) if i.pairs else {}

def moves(model): return dict(baseline={}) | model.changes

def goals(rs): return [g for g in vars(rs[0]) if g != "x"]

def risky(pairs, x):
  "Bad together: sum of w * 2**(ka*x[a] + kb*x[b] - t), when that is >= 1."
  n = 0
  for a, b, w, ka, kb, t in pairs:
    n += w * 2 ** e if (e := ka * x[a] + kb * x[b] - t) >= 0 else 0
  return n

# -- run : guess every unknown, then score a project ----------------------
def guess(part):
  "One guess at a Part's unknowns. a and b are tied: both from one draw."
  (a0, a1), (b0, b1) = part.base, part.power
  a = some(a0, a1)
  return o(a=a, b=b0 + (b1 - b0) * (a - a0) / (a1 - a0 + 1e-32),
           ms=[some(lo, hi) for *_, lo, hi in part.nudges])

def tunings(model):
  "One guess at every unknown in the model."
  return {g: [guess(p) for p in parts] for g, parts in model.goals.items()}

def score(part, t, x, size):
  "A Part's value for ratings x, under the guess t."
  a, b = t.a, t.b
  for (k, how, pivot, *_), m in zip(part.nudges, t.ms):
    v = m * (x[k] - pivot)
    if how == "^": b += .01 * v
    else: a *= 1 + v
  return a * size ** b

def run(model, proj, t=None):
  "One run: a project from its ranges, scored under t (or a new guess)."
  x = {k: random.randint(*v)
       for k, v in (model.drivers | model.usual | proj).items()}
  t, n = t or tunings(model), model.size(x)
  y = {g: sum(score(p, tp, x, n) for p, tp in zip(parts, t[g]))
       for g, parts in model.goals.items()}
  return o(x=x, **y, **model.also(x))

def runs(model, proj, n=1000, seed=1, t=None):
  "n runs, always from the same seed: so the same project scores the same."
  random.seed(seed); return [run(model, proj, t) for _ in range(n)]

# -- report : many runs as one line: every goal, and one score for all ----
def mid(xs): return sorted(xs)[len(xs) // 2]

def spans(got):
  "Per goal: the 10th and 90th percentile, over every run in got."
  span = {}
  for g in goals(list(got.values())[0]):
    xs = sorted(getattr(r, g) for rs in got.values() for r in rs)
    span[g] = xs[len(xs) // 10], xs[9 * len(xs) // 10]
  return span

def d2h(r, span):
  "Distance to heaven: 0 if every goal is at its least, 1 if at its most."
  d = 0
  for g, (lo, hi) in span.items():
    d += max(0, min(1, (getattr(r, g) - lo) / (hi - lo + 1e-32))) ** 2
  return (d / len(span)) ** .5

def row(k, rs, span):
  "Runs rs, named k: d2h (median, 25%, 75%), k, then each goal's median."
  ds = sorted(d2h(r, span) for r in rs); n = len(ds)
  return (ds[n // 2], ds[n // 4], ds[3 * n // 4], k,
          [mid([getattr(r, g) for r in rs]) for g in span])

def bar(a, mid, b, lo, hi, w=40):
  "On a line from lo to hi: dashes from a to b, a star at mid."
  def at(v): return int((w - 1) * (v - lo) / (hi - lo + 1e-32))
  s = [" "] * w; s[w // 2] = "|"
  for j in range(at(a), at(b) + 1): s[j] = "-"
  s[at(mid)] = "*"
  return "".join(s)

def heading(span, txt=""):
  return f"{txt:9}" + "".join(f"{g:>8}" for g in span) + "   d2h"

def line(r, w=30):
  "A row as text; its d2h drawn on a line w wide, from 0 to 1."
  m, a, b, k, mids = r
  return (f"{k:9}" + "".join(f"{v:8,.0f}" for v in mids) +
          f"{m:6.2f} {bar(a, m, b, 0, 1, w)}")

# -- eg : checks, on a toy model: --x runs eg_x (see lib.py) --------------
class Toy(Model):
  "What a job costs: more if rushed; less with skill; a plan tames size."
  drivers = (lohi("rush skill", 1, 5) | lohi("plan", 1, 6) |
             dict(size=(10, 100), scale=(10, 100)))
  goals = dict(cost=[Part(lin("rush", .1, .2) + lin("skill", -.2, -.1) +
                          exp("plan", -1.5, -1),
                          base=(2, 4), power=(1.1, .9))])
  pairs = [("rush", "skill", 1, 1, -1, 2)]

def eg_guess():
  "a and b are tied: here, b falls from 1.1 to .9 as a goes from 2 to 4"
  random.seed(the.seed); part = Toy().goals["cost"][0]
  for _ in range(5):
    t = guess(part)
    print(f"  a {t.a:.2f}  b {t.b:.3f}  slopes",
          *(f"{m:5.2f}" for m in t.ms))
    assert 2 <= t.a <= 4 and abs(t.b - (1.1 - .1 * (t.a - 2))) < 1e-9

def eg_nudge():
  "under one guess: a rush costs more; skill, or a plan, costs less"
  random.seed(the.seed); m = Toy(); t = tunings(m)
  def cost(**also):
    return run(m, lohi("rush skill plan", 3, 3) | dict(size=(50, 50)) |
               {k: (v, v) for k, v in also.items()}, t).cost
  got = dict(nominal=cost(), rush=cost(rush=5), skill=cost(skill=5),
             plan=cost(plan=6))
  for k, v in got.items(): print(f"  {k:8} {v:6.0f}")
  assert got["rush"] > got["nominal"] > max(got["skill"], got["plan"])

def eg_risky():
  "a rush with no skill is risky; nominal is not"
  m = Toy()
  bad = m.also(dict(rush=5, skill=1))["risk"]
  ok = m.also(dict(rush=3, skill=3))["risk"]
  print(" ", bad, ok)
  assert bad == 4 and ok == 0

def eg_report():
  "three ways to do the job; the skilled one is nearest to heaven"
  m = Toy()
  got = {k: runs(m, proj, the.n, the.seed) for k, proj in dict(
           as_is={}, rushed=lohi("rush", 5, 5),
           skilled=lohi("skill", 5, 5)).items()}
  span = spans(got)
  rows = sorted(row(k, rs, span) for k, rs in got.items())
  print("  " + heading(span))
  for r in rows: print("  " + line(r))
  assert [r[3] for r in rows] == ["skilled", "as_is", "rushed"]

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

if __name__ == "__main__": cli(the, globals())
