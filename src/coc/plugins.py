#!/usr/bin/env python3 -B
# plugins.py : models with names. Each is a subclass of Model (see
# core.py) that says: its drivers; the nudges that make its goals; the
# pairs of drivers that are risky together; some projects; and some
# changes to try on them.
#   Coc    COCOMO-II effort (person-months), COQUALMO defects, Madachy's
#          risk; four NASA projects and nine drastic changes (Figs 4, 5
#          of Menzies et al., "How to Avoid Drastic Software Process
#          Change", ICSE 2009; --changes is its Fig 2)
#   Agile  an agile team. Invented; calibrated on no data
#   Ai     software built with AI help. Agile, with other drivers; ditto
# A project, and a change, is a dict of ranges, one per driver it speaks
# of. So project | change is the changed project. theory.md has a note
# on every driver of every model.
# To add a model: subclass Model (or a model near yours); add it to MODELS.
# Then, the duel: methods (HOWS) that pin a project's drivers by
# themselves, to bring it near heaven; and each model's named changes,
# as methods that pin once. Can a search that stays inside a project's
# own ranges beat a drastic change? To add a method: write the
# generator; add it to HOWS.
#   python3 plugins.py -h          every command and setting
#   python3 plugins.py --changes   each project, under each change
#   python3 plugins.py -model agile --changes     another model
#   python3 plugins.py --duel      -how against -vs, many seeds
#   python3 plugins.py --tui       the duel's screen (see tui.py)
#   python3 plugins.py --hand      change a project by hand (see tui.py)
#   python3 plugins.py --all       run every check
import random
from types import SimpleNamespace as o
from core import the, lohi, lin, exp, Part, Model, risky  # core finds src/
from core import goals, moves, tunings, run, runs, spans, row, heading
from core import line
from lib import cli
from duel import Task, commands

vars(the).update(                    # to core's settings, add ours
  model="coc",                       # which of MODELS to run
  project="flight",                  # which of its projects
  repeats=20,                        # the duel: seeds in a round
  how="seesaw", vs="personnel",      # the duel: its two methods, A and B
  looks=100)                         # the duel: runs in each look

def high(a, b): return (a, b, 1, 1, -1, 2)       # risky: a high, b low
def both(a, b): return (a, b, 1, 1, 1, 8)        # risky: both are high

def phase(perKloc, adds, cuts, rm, good):
  "A COQUALMO phase: defects put in, nudged; then the removers' cut."
  return Part(lin("cplx data pvol ruse stor time", *adds) +
              lin(good, *cuts) + lin("aa etat pr", -rm[1], -rm[0], 1),
              base=(perKloc, perKloc))

# -- coc : ratings are 1 (very low) to 6 (extra high); size is kloc -------
class Coc(Model):
  "COCOMO-II effort, COQUALMO defects, Madachy risk."
  unit = "kloc"
  sf   = "prec flex resl team pmat"              # more = smaller power
  up   = "rely docu data pvol time stor cplx ruse"         # more effort
  down = "acap pcap pcon apex plex ltex tool sced site"    # less effort
  good = ("prec resl team pmat rely docu "       # more = fewer defects
          "acap pcon apex plex ltex tool sced site")
  drivers = (lohi(" ".join([sf, up, down, "aa etat pr"]), 1, 5) |
             lohi(sf + " cplx site aa etat pr", 1, 6) |
             lohi("data pvol", 2, 5) | lohi("time stor", 3, 6) |
             lohi("ruse", 2, 6) | dict(kloc=(2, 2000), scale=(10, 100)))
  goals = dict(
    effort=[Part(exp(sf, -1.5, -1) + lin(up, .073, .21) +
                 lin(down, -.187, -.078),
                 base=(2.3, 9.18), power=(1.1, .85))],
    defects=[phase(10, (.0166, .38), (-.215, -.035), (0, .14), good),
             phase(20, (.0066, .145), (-.325, -.05), (0, .156),
                   good + " pcap"),
             phase(30, (.0066, .145), (-.29, -.05), (.1, .176),
                   good + " pcap")])
  def also(i, x): return dict(risk=risky(i.pairs, x) / 3.73)

  # Risky pairs x,y. Risk grows as 2**(kx*x + ky*y - t), when that power
  # is zero or more; w is how many of Madachy's six risk groups cite the
  # pair. E.g. ("sced","rely",2,-1,1,3): tight schedule, high reliability.
  pairs = (           # x, y, w, kx, ky, t
    ("sced","rely",2,-1, 1, 3), ("sced","cplx",1,-1, 1, 3),
    ("sced","time",3,-1, 1, 3), ("sced","pvol",2,-1, 1, 3),
    ("sced","tool",2,-1,-1,-3), ("sced","acap",2,-1,-1,-4),
    ("sced","apex",2,-1,-1,-4), ("sced","pcap",2,-1,-1,-4),
    ("sced","plex",2,-1,-1,-4), ("sced","ltex",2,-1,-1,-3),
    ("sced","pmat",2,-1,-1,-3), ("rely","acap",2, 1,-1, 2),
    ("rely","pcap",2, 1,-1, 2), ("rely","pmat",1, 1,-1, 2),
    ("cplx","acap",2, 1,-1, 3), ("cplx","pcap",2, 1,-1, 3),
    ("cplx","tool",2, 1,-1, 3), ("ruse","apex",3, 1,-1, 3),
    ("ruse","ltex",3, 1,-1, 3), ("pmat","acap",2,-1,-1,-3),
    ("pmat","pcap",2, 1,-1, 3), ("stor","acap",2, 1,-1, 3),
    ("stor","pcap",2, 1,-1, 3), ("time","acap",2, 1,-1, 3),
    ("time","pcap",1, 1,-1, 3), ("time","tool",2, 1,-1, 4),
    ("tool","acap",2,-1,-1,-3), ("tool","pcap",2,-1,-1,-3),
    ("tool","pmat",1,-1,-1,-3), ("ltex","pcap",1,-1,-1,-4),
    ("pvol","plex",2, 1,-1, 3), ("team","apex",2,-1,-1,-3),
    ("team","sced",1,-1,-1,-3), ("team","site",1,-1,-1,-3))


  jpl = (lohi("pmat data", 2, 3) | lohi("time stor", 3, 4) |
         lohi("acap pcap", 3, 5) | lohi("plex ltex", 1, 4) |
         dict(apex=(2, 5), tool=(2, 2), sced=(3, 3)))
  projects = dict(
    flight = jpl | dict(kloc=(7, 418), rely=(3, 5), cplx=(3, 6)),
    ground = jpl | dict(kloc=(11, 392), rely=(1, 4), cplx=(1, 4)),
    osp    = (lohi("prec", 1, 2) | lohi("flex", 2, 5) |
              lohi("team acap pcon apex tool", 2, 3) | lohi("pmat", 1, 4) |
              lohi("stor", 3, 5) | lohi("ruse docu ltex", 2, 4) |
              lohi("cplx", 5, 6) | lohi("data pcap plex site", 3, 3) |
              lohi("resl sced", 1, 3) | lohi("pvol", 2, 2) |
              lohi("rely", 5, 5) | dict(kloc=(75, 125))),
    osp2   = (lohi("prec", 3, 5) | lohi("pmat", 4, 5) |
              lohi("docu", 3, 4) |
              lohi("ltex", 2, 5) | lohi("sced", 2, 4) |
              lohi("flex team time stor pvol pcap pcon", 3, 3) |
              lohi("rely tool", 5, 5) |
              lohi("resl data ruse cplx acap apex plex", 4, 4) |
              dict(kloc=(75, 125), site=(6, 6))))

  changes = dict(
    personnel = lohi("acap pcap pcon apex plex ltex", 5, 5),
    tools     = (lohi("time stor", 3, 3) | lohi("tool", 5, 5) |
                 dict(pvol=(2, 2), site=(6, 6))),
    precflex  = lohi("prec flex", 5, 5),
    archrisk  = lohi("resl", 5, 5),
    relax     = lohi("sced", 5, 5),
    process   = lohi("pmat", 5, 5),
    less      = dict(data=(2, 2), scale=(50, 50)),   # build half of it
    team      = lohi("team", 5, 5),
    quality   = lohi("rely docu cplx", 1, 1) | lohi("time", 3, 3))

# -- agile : an invented model; calibrated on no data ---------------------
# The same engine, other drivers. Size is story points; effort is
# person-days. Ratings run from 1 (very low) to 5 (very high); 3 is
# nominal, and changes nothing. The drivers are agile folklore (big
# teams talk more than they build; debt compounds; ship small batches;
# limit work in progress). The slope ranges are guesses. So: use it to
# compare changes, not to quote numbers.
#   debt  technical debt left in     crowd  people on the team
#   batch size of each release       refac  refactoring, as you go
#   ci    continuous integration     arch   how modular the design is
#   churn requirements that change   wip    work in progress, at once
#   deps  waits on other teams       sprd   sites the team is spread over
#   dod   how strict "done" is       pair   pair programming
#   tdd   tests written first        revu   code review
#   skill how able, how broad        stay   how long the team has been one
#   po    product owner at hand      auto   automated tests
#   rush  pressure to ship
class Agile(Model):
  "An agile team: story points in; person-days, defects, risk out."
  unit = "points"
  drivers = (lohi("debt crowd batch refac ci arch churn wip deps sprd "
                  "dod pair tdd revu skill stay po auto rush", 1, 5) |
             dict(points=(50, 2000), scale=(10, 100)))
  goals = dict(
    effort=[Part(exp("debt crowd batch", .5, 2, 3) +       # bigger power
                 exp("refac ci arch", -2, -.5, 3) +        # smaller
                 lin("churn wip deps sprd dod pair tdd revu", .05, .2) +
                 lin("skill stay po auto rush", -.18, -.06),
                 base=(1, 3), power=(1.1, .95))],
    defects=[Part(lin("churn wip deps debt batch rush", .05, .25) +
                  lin("skill stay po dod pair ci refac", -.2, -.05) +
                  lin("tdd revu auto", -.15, -.05, 1),     # removers
                  base=(.2, .6))])
  pairs = (high("rush", "auto"), high("rush", "dod"),
           high("debt", "refac"), high("churn", "po"),
           high("crowd", "ci"), high("crowd", "arch"),
           high("batch", "auto"), high("wip", "stay"),
           both("deps", "sprd"), both("churn", "batch"),
           ("skill", "pair", 1, -1, -1, -4))


  projects = dict(
    startup = (lohi("crowd tdd dod", 1, 2) | lohi("rush churn po", 4, 5) |
               lohi("debt", 3, 5) | lohi("auto revu", 1, 3) |
               lohi("sprd deps", 1, 1) | dict(points=(50, 300))),
    scaleup = (lohi("crowd deps wip", 3, 5) | lohi("debt rush", 3, 4) |
               lohi("ci auto", 2, 4) | lohi("stay", 1, 3) |
               dict(points=(300, 1500))),
    bank    = (lohi("crowd deps batch dod revu", 4, 5) |
               lohi("sprd", 3, 5) | lohi("po arch", 1, 3) |
               lohi("churn", 2, 3) | dict(points=(500, 2000))),
    squad   = (lohi("ci auto stay", 4, 5) | lohi("tdd skill", 3, 5) |
               lohi("batch crowd", 1, 2) | lohi("debt", 1, 3) |
               dict(points=(100, 600))))

  changes = dict(
    xp       = lohi("tdd pair refac", 5, 5),
    devops   = lohi("ci auto", 5, 5) | lohi("batch", 1, 1),
    focus    = lohi("wip deps", 1, 1),
    paydebt  = lohi("debt", 1, 1),
    split    = lohi("crowd", 1, 1) | lohi("arch", 5, 5),
    together = lohi("sprd", 1, 1) | lohi("po", 5, 5),
    people   = lohi("skill stay", 5, 5),
    mvp      = dict(scale=(50, 50)),               # build half of it
    crunch   = lohi("rush", 5, 5) | lohi("dod revu", 1, 1))

# -- ai : software built with AI help; invented; calibrated on no data ----
# Size and effort as in agile: story points in, person-days out; ratings
# 1 to 5; 3 is nominal. The one idea: AI makes writing cheap, so the work
# moves to saying what is wanted, to checking what came back, and to
# redoing what was wrong. Trials disagree on whether AI help saves time
# at all; so the slope of use spans zero (in some runs, more AI is
# slower). auton is in twice: it saves effort, and it bends the power up
# (unchecked errors compound).
#   use    share of the code AI writes  auton  how long AI runs unchecked
#   bloat  how much made code is kept   rework how much is sent back
#   revM   review by people             revA   review by machines
#   ctx    how much the AI can see      tests  tests that can judge output
#   mods   how modular the code is      novel  how new the work is
#   rules  rules on how AI may be used  drift  how fast the tools change
#   guard  limits on what AI may touch  llm    how able the model is
#   spec   how exact the asks are       skill  how able the people are
#   fluen  practice at working with AI
class Ai(Agile):
  "Software built with AI help: story points in; days, defects, risk out."
  drivers = (lohi("use auton bloat rework revM revA ctx tests mods novel "
                  "rules drift guard llm spec skill fluen", 1, 5) |
             dict(points=(50, 2000), scale=(10, 100)))
  goals = dict(
    effort=[Part(exp("auton bloat", .5, 2, 3) +            # bigger power
                 exp("revA ctx tests mods", -2, -.5, 3) +  # smaller
                 lin("use", -.25, .1) + lin("auton", -.2, -.05) +
                 lin("revM rework novel rules drift guard", .05, .2) +
                 lin("llm spec skill fluen", -.18, -.06),
                 base=(1, 3), power=(1.1, .95))],
    defects=[Part(lin("use auton bloat rework novel drift", .05, .25) +
                  lin("llm spec skill fluen ctx mods", -.2, -.05) +
                  lin("revM revA tests", -.15, -.05, 1),   # removers
                  base=(.2, .6))])
  pairs = (high("auton", "tests"), high("auton", "guard"),
           high("auton", "revM"), high("auton", "revA"),
           high("auton", "spec"), high("use", "skill"),
           high("use", "revM"), high("use", "ctx"), both("use", "novel"),
           high("bloat", "revM"), high("rework", "revM"),
           high("rework", "tests"), high("rules", "guard"),
           high("drift", "fluen"))
  projects = dict(
    solo   = (lohi("use auton bloat", 4, 5) | lohi("rework", 3, 5) |
              lohi("revM revA tests guard", 1, 2) | lohi("spec", 1, 3) |
              lohi("skill", 2, 4) | dict(points=(50, 200))),
    team   = (lohi("use revM tests", 3, 4) | lohi("auton", 2, 3) |
              lohi("revA fluen", 2, 4) | dict(points=(200, 1000))),
    legacy = (lohi("ctx mods", 1, 2) | lohi("rules revM", 4, 5) |
              lohi("novel rework", 3, 4) | lohi("use", 1, 3) |
              lohi("guard", 3, 5) | dict(points=(500, 2000))),
    agents = (lohi("use auton llm", 5, 5) | lohi("revM", 2, 3) |
              lohi("revA tests guard ctx spec", 4, 5) |
              lohi("rework", 2, 4) | dict(points=(200, 1500))))
  changes = dict(
    allin   = lohi("use auton", 5, 5),
    noai    = lohi("use auton", 1, 1),
    harness = lohi("tests guard", 5, 5),
    context = lohi("ctx mods", 5, 5),
    specs   = lohi("spec", 5, 5),
    reviewM = lohi("revM", 5, 5),
    reviewA = lohi("revA", 5, 5),
    once    = lohi("rework", 1, 1),              # right the first time
    lean    = lohi("bloat", 1, 1),
    train   = lohi("fluen skill", 5, 5),
    upgrade = lohi("llm", 5, 5),
    yolo    = lohi("auton", 5, 5) | lohi("revM revA guard", 1, 1),
    mvp     = dict(scale=(50, 50)))

MODELS = dict(coc=Coc, agile=Agile, ai=Ai)

# -- hows : methods that pin drivers, to bring a project near heaven ------
# Heaven: every goal at zero. d2h is 0 there; 1 where every goal is at
# (or past) the 90th percentile of the project under its named changes.
# A method is a generator, how(m, base, look, rnd). base: the project's
# ranges. look(pins): the project's score under those pins (a row: see
# core.py; row[0] is its d2h). rnd: the method's own random numbers. It
# yields (pins, row) each time it decides something. A search pins only
# inside the project's ranges, and never its size. A named change (of
# which each model has several) may pin anything, anywhere.
def free(m, base, rnd):
  "The drivers a search may pin, shuffled: not the size; not the fixed."
  ks = [k for k, (lo, hi) in base.items() if lo < hi and k != m.unit]
  rnd.shuffle(ks); return ks

def rand(m, base, look, rnd):
  "Pin every free driver at one end of its range, without looking."
  pins = {}
  for k in free(m, base, rnd):
    v = rnd.choice(base[k]); pins = pins | {k: (v, v)}
    yield pins, look(pins)

def seesaw(m, base, look, rnd):
  "Try each free driver at its low, and its high, end; keep what helps."
  pins = {}; now = look(pins)
  for k in free(m, base, rnd):
    lo, hi = [pins | {k: (v, v)} for v in base[k]]
    a, b = look(lo), look(hi)
    new, got = (a, lo) if a[0] < b[0] else (b, hi)
    if new[0] < now[0]: pins, now = got, new
    yield pins, now

def change(pins):
  "A method that makes one named change, and stops."
  def how(m, base, look, rnd): yield pins, look(pins)
  return how

HOWS = dict(rand=rand, seesaw=seesaw)

# -- task : what the duel runs --------------------------------------------
def Search():
  "Pin drivers of -project, of -model. Cost: 100 * d2h, on fresh runs."
  m = MODELS[the.model]()
  hows = HOWS | {k: change(pins) for k, pins in moves(m).items()}
  if the.project not in m.projects: the.project = list(m.projects)[0]
  if the.how not in hows: the.how = "seesaw"     # e.g. the model changed
  if the.vs not in hows: the.vs = "baseline"
  base = m.drivers | m.usual | m.projects[the.project]
  span = spans({k: runs(m, base | pins, the.looks, the.seed)
                for k, pins in moves(m).items()})
  span = {g: (0, hi) for g, (_, hi) in span.items()}   # heaven: all zero
  def trial(how, seed):
    def look(pins, seed=seed):
      return row(how, runs(m, base | pins, the.looks, seed), span)
    def step(n, pins, r, cost=None):
      return o(m=m, base=base, goals=list(span), pins=pins, row=r, n=n,
               cost=cost)
    n, pins = 0, {}
    for n, (pins, r) in enumerate(hows[how](m, base, look,
                                            random.Random(seed)), 1):
      yield step(n, pins, r)
    r = look(pins, seed + 1000)                  # fresh runs judge it
    yield step(n, pins, r, 100 * r[0])
  def say(s):
    last = [f"{k}={v}" for k, (v, _) in s.pins.items()][-1:]
    return (f"{s.n:3} d2h {s.row[0]:.2f} " +
            " ".join(f"{g} {v:,.0f}" for g, v in zip(s.goals, s.row[4])) +
            f"  {len(s.pins)} pinned " + " ".join(last))
  return Task(hows, dict(model=list(MODELS), project=list(m.projects)),
              trial=trial, say=say, up=False, won="IS NEARER HEAVEN",
              lo=0, hi=100, hz=5, top=80,
              note="cost: 100 * d2h, judged on fresh runs; less is better")

# -- eg : commands: --x runs eg_x (see lib.py) ----------------------------
def model(): return MODELS[the.model]()

def show(txt, rs):
  "One line: the 10th, 50th and 90th percentile of every goal."
  cols = [sorted(getattr(r, g) for r in rs) for g in goals(rs)]
  print(f"  {txt:8}", *(f"{xs[len(xs) * p // 10]:6,.0f}"
                        for xs in cols for p in [1, 5, 9]))

def head(gs):
  print(f"  {'':8}", *(f"{g:^20}" for g in gs))
  print(f"  {'':8}", *(f"{p:>6}" for p in ["10%", "50%", "90%"] * len(gs)))

def eg_sane():
  "coc, one guess at the tunings; change one thing; the right score moves"
  random.seed(the.seed); m = Coc(); t = tunings(m)
  def go(**also):
    return run(m, lohi(" ".join(m.drivers), 3, 3) |
               dict(kloc=(100, 100), scale=(100, 100)) |
               {k: (v, v) for k, v in also.items()}, t)
  base, staff = go(), go(acap=5, pcap=5)
  test, rush = go(aa=6, etat=6, pr=6), go(sced=1, rely=5, time=6)
  for txt, r in [("all nominal", base), ("better staff", staff),
                 ("more testing", test), ("rush hard code", rush)]:
    print(f"  {txt:15} pm {r.effort:7,.0f}  bugs {r.defects:7,.0f}"
          f"  risk {r.risk:4.1f}")
  assert staff.effort < base.effort and test.defects < base.defects
  assert rush.effort > base.effort and rush.risk > base.risk == 0

def eg_trade():
  "agile, one guess: xp costs effort, cuts defects; a crunch, the reverse"
  random.seed(the.seed); m = Agile(); t = tunings(m)
  def go(change):
    return run(m, lohi(" ".join(m.drivers), 3, 3) |
               dict(points=(500, 500), scale=(100, 100)) | change, t)
  base, xp, crunch = go({}), go(m.changes["xp"]), go(m.changes["crunch"])
  for txt, r in [("all nominal", base), ("xp", xp), ("crunch", crunch)]:
    print(f"  {txt:12} days {r.effort:6,.0f}  bugs {r.defects:5,.0f}"
          f"  risk {r.risk:3.0f}")
  assert xp.effort > base.effort > crunch.effort
  assert xp.defects < base.defects < crunch.defects
  assert crunch.risk > base.risk == 0

def eg_split():
  "ai: is more AI use faster? that depends on the guess: trials disagree"
  random.seed(the.seed); m = Ai(); n = 0
  nominal = (lohi(" ".join(m.drivers), 3, 3) |
             dict(points=(500, 500), scale=(100, 100)))
  for _ in range(100):
    t = tunings(m)
    n += (run(m, nominal | lohi("use", 5, 5), t).effort <
          run(m, nominal, t).effort)
  print(f"  more AI use was faster in {n} of 100 guesses")
  assert 0 < n < 100

def eg_unsure():
  "which hides more: not knowing the project, or not knowing the tunings?"
  random.seed(the.seed); m = model()
  proj, t = list(m.projects.values())[0], tunings(m)
  x = {k: (v, v) for k, v in run(m, proj).x.items()}
  got = dict(project=runs(m, proj, the.n, the.seed, t),
             tunings=runs(m, x, the.n, the.seed),
             both=runs(m, proj, the.n, the.seed))
  head(goals(got["both"]))
  for k, rs in got.items(): show(k, rs)

def eg_projects():
  "every project, the.n runs each"
  m = model()
  got = {k: runs(m, proj, the.n, the.seed)
         for k, proj in m.projects.items()}
  head(goals(list(got.values())[0]))
  for k, rs in got.items(): show(k, rs)

def eg_changes():
  "every project under every change: median goals; d2h, 25% to 75%"
  m = model()
  for name, proj in m.projects.items():
    got = {k: runs(m, proj | change, the.n, the.seed)
           for k, change in moves(m).items()}
    span = spans(got)
    print("\n  " + heading(span, name))
    for r in sorted(row(k, rs, span) for k, rs in got.items()):
      print("  " + line(r))

def eg_hand():
  "a screen: change a project by hand, and see what that does"
  import tui; tui.hand(MODELS, the.model)

def eg_all():
  "run every check; then the duel's --picks, --compare, --duel, --watch"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k not in ("eg_all", "eg_hand"):
      print("#", k[3:]); f()
  commands(the, Search)["eg_all"]()

def main(): cli(the, commands(the, Search) | globals())

if __name__ == "__main__": main()
