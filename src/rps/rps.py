#!/usr/bin/env python3
# rps.py : rock, paper, scissors. The model (rules, strategy files,
# matches, stats) plus the ascii art, and a command line for all of it.
#   python3 rps.py -b human -play              you vs a strategy
#   python3 rps.py -a wsls -b rock -match      two strategies, then stats
#   python3 rps.py -games 200 -league          everyone vs everyone
#   python3 rps.py -list                       strategies, notes
#   python3 rps.py -a human -b wsls -tui       the screen (rpsui.py)
#   python3 rps.py -name mine -edit            a strategy, in $EDITOR
#   python3 rps.py -h                          every command and setting
# Settings (-a, -games ...) go before the commands that use them; a
# boolean (-each) flips. -seed may be "random": a fresh seed, printed.
# Design rule: anything the TUI (rpsui.py) can show or do, this command
# line can do in batch. So the TUI only draws what the model computes.
import glob, importlib.util, json, os, random, shlex, subprocess, sys, time
from types import SimpleNamespace as o
from cli import cli
from collections import Counter

DIR   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies")
MOVES = ["rock", "paper", "scissors"]
BEATS = dict(rock="scissors", paper="rock", scissors="paper")

# -- strategies -----------------------------------------------------------
def strategies():
  "Paths of every strategy file (a leading _ hides one)."
  return sorted(p for p in glob.glob(os.path.join(DIR, "*.py"))
                if not os.path.basename(p).startswith("_"))

class Bot:
  "One strategy file. Reloads when saved; a broken file plays randomly."
  def __init__(self, path):
    self.path, self.name = path, os.path.basename(path)[:-3]
    self.mtime, self.fn, self.err, self.doc = 0, None, "", ""

  def move(self, me, them):
    if (m := os.path.getmtime(self.path)) != self.mtime:
      self.mtime = m
      try:
        spec = importlib.util.spec_from_file_location(self.name, self.path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.fn, self.err = mod.play, ""
        self.doc = (mod.__doc__ or "").strip().split("\n")[0]
      except Exception as e: self.fn, self.err = None, f"load: {e}"
    try:
      v = self.fn(me[:], them[:])
      if v not in MOVES: raise ValueError(f"returned {v!r}")
      return v
    except Exception as e:
      self.err = self.err or f"play: {e}"
      return random.choice(MOVES)

# -- matches --------------------------------------------------------------
def judge(ma, mb):
  "Who won: 'a', 'b' or 'd' (draw)."
  return "d" if ma == mb else "a" if BEATS[ma] == mb else "b"

RECENT = 60                     # games shown in the recent strip and sparkline

class Arena:
  "Every strategy file, two of them playing (a, b), and the match so far."
  def __init__(self, seed=1):
    self.bots, self.seed, self.a, self.b = {}, seed, None, None
    self.rescan()
    bots = list(self.bots.values())
    if bots: self.a, self.b = bots[0], bots[min(1, len(bots) - 1)]
    self.reset()

  def rescan(self):
    "Pick up strategy files added or deleted since last time."
    self.bots = {p: self.bots.get(p) or Bot(p) for p in strategies()}
    self.scanned = time.time()
    for who in "ab":                  # a deleted file falls back to the first
      if getattr(self, who) not in self.bots.values():
        setattr(self, who, next(iter(self.bots.values()), None))

  def reset(self):
    random.seed(self.seed)          # every match replays from the seed
    self.ha, self.hb, self.results, self.lead = [], [], [], [0]
    self.last, self.said = None, ""

  def pick(self, a, b):
    "Choose players by name; restart the match."
    named = {bot.name: bot for bot in self.bots.values()}
    self.a, self.b = named[a], named[b]
    self.reset()

  def run(self, n):
    for _ in range(n): self.step()

  def stats(self):
    "Everything the TUI's stats pane shows, as plain data."
    n, c = len(self.results), Counter(self.results)
    edge = 100 * (c["a"] - c["b"]) / n if n else 0
    mix = lambda h: {v: round(100 * h.count(v) / len(h), 1) if h else 0 for v in MOVES}
    note = lambda bot: bot.err or bot.doc
    return dict(seed=self.seed, games=n, a=self.a.name, b=self.b.name,
                wins=dict(a=c["a"], b=c["b"], draws=c["d"]),
                pct={k: round(100 * c[r] / n, 1) if n else 0
                     for k, r in [("a", "a"), ("b", "b"), ("draws", "d")]},
                edge=round(edge, 1),
                leader=None if abs(edge) < 2 else (self.a.name if edge > 0 else self.b.name),
                lead=self.lead[-1], lead_lo=min(self.lead), lead_hi=max(self.lead),
                recent=strip(self.results[-RECENT:]), lead_tail=self.lead[-RECENT:],
                mix=dict(a=mix(self.ha), b=mix(self.hb)),
                notes=dict(a=note(self.a), b=note(self.b)),
                broken=dict(a=bool(self.a.err), b=bool(self.b.err)))

  def step(self):
    if not (self.a and self.b): return
    ma, mb = self.a.move(self.ha, self.hb), self.b.move(self.hb, self.ha)
    self.ha.append(ma); self.hb.append(mb)
    r = judge(ma, mb)
    self.said = {"a": self.a.name, "b": self.b.name, "d": "draw"}[r]   # the winner
    self.results.append(r)
    self.lead.append(self.lead[-1] + (r == "a") - (r == "b"))
    self.last = (ma, mb)

def league(n=1000, seed=1):
  "Every strategy vs every other: net win % (wins - losses) of row vs column."
  ar = Arena(seed); names = [bot.name for bot in ar.bots.values()]
  net = {}
  for a in names:
    for b in names:
      ar.pick(a, b); ar.run(n); net[a, b] = ar.stats()["edge"]
  avg = {a: round(sum(net[a, b] for b in names if b != a) / max(1, len(names) - 1), 1)
         for a in names}
  return names, net, avg

SPARK = "▁▂▃▄▅▆▇█"

def spark(vals):
  "A sparkline: one bar per value, scaled to their range."
  lo, hi = min(vals), max(vals)
  return "".join(SPARK[int((v - lo) / (hi - lo + 1e-9) * 7)] for v in vals)

def strip(results):
  "Results as one character each: A won, B won, . draw."
  return "".join(dict(a="A", b="B", d="·")[r] for r in results)

def leader_line(st):
  return ("level" if st["leader"] is None else
          f"{st['leader']} ahead by {abs(st['edge']):.1f}% (wins - losses)")

# -- ascii art ------------------------------------------------------------
HANDS = dict(
  rock    = ["    _______", "---'   ____)", "      (_____)",
             "      (_____)", "      (____)", "---.__(___)"],
  paper   = ["     _______", "---'    ____)____", "           ______)",
             "          _______)", "         _______)", "---.__________)"],
  scissors= ["    _______", "---'   ____)____", "          ______)",
             "       __________)", "      (____)", "---.__(___)"])
W, GAP = 18, " " * 8

def mirror(hand):
  "Flip a hand to face left: reverse each line, swap the parens."
  return [s.ljust(W)[::-1].translate(str.maketrans("()", ")(")) for s in hand]

def scene(na, nb, ma, mb, said=""):
  "Two players' names, their hands, their moves; then `said`, if any."
  rows = [na.upper().center(W) + GAP + nb.upper().center(W), ""]
  rows += [x.ljust(W) + GAP + y for x, y in zip(HANDS[ma], mirror(HANDS[mb]))]
  rows += ["", ma.upper().center(W) + "vs".center(8) + mb.upper().center(W)]
  return rows + (["", said.center(2 * W + 8)] if said else [])

# -- command line ---------------------------------------------------------
def play(foe="rand"):
  "You vs a strategy, one game per keypress."
  bot, mine, theirs = Bot(os.path.join(DIR, foe + ".py")), [], []
  score, keys = dict(a=0, b=0), dict(r="rock", p="paper", s="scissors")
  print(f"you vs {foe}")
  while True:
    try: k = input("r)ock p)aper s)cissors q)uit > ").strip().lower()[:1]
    except (EOFError, KeyboardInterrupt): k = "q"     # ctrl-d, ctrl-c
    if k == "q": return print(f"\nbye. final: you {score['a']}, {foe} {score['b']}")
    if k not in keys: continue
    me, cpu = keys[k], bot.move(theirs, mine)          # cpu sees only the past
    mine.append(me); theirs.append(cpu)
    r = judge(me, cpu)
    said = dict(a="you win", b="you lose", d="draw")[r]
    if r != "d": score[r] += 1
    print("\n" + "\n".join(scene("you", foe, me, cpu, said)) + "\n")
    if bot.err: print(f"({foe} is broken, playing randomly: {bot.err})")
    print(f"score: you {score['a']}, {foe} {score['b']}")

def report(st):
  "The stats pane, as text."
  a, b, w, p = st["a"], st["b"], st["wins"], st["pct"]
  out = [f"{a} vs {b}   {st['games']} games   seed {st['seed']}",
         f"LEADER  {leader_line(st)}"]
  out += [f"  {name:14} {w[k]:7} {p[k]:5.1f}%" for name, k in [(a, "a"), (b, "b"), ("draws", "draws")]]
  out += [f"recent  {st['recent']}", f"A lead  {spark(st['lead_tail'])}",
          f"        now {st['lead']:+d}  (range {st['lead_lo']:+d} .. {st['lead_hi']:+d})",
          "moves thrown"]
  out += [f"  {name:14} " + "  ".join(f"{v} {st['mix'][k][v]:3.0f}%" for v in MOVES)
          for name, k in [(a, "a"), (b, "b")]]
  out += [f"  {name}: {'BROKEN ' if st['broken'][k] else ''}{st['notes'][k]}"
          for name, k in [(a, "a"), (b, "b")]]
  return "\n".join(out)

def match(a, b, n, seed, each=False, hands=False, as_json=False):
  "Two strategies, n games, no screen. Same seed + same bots = same as the TUI."
  ar = Arena(seed); ar.pick(a, b)
  for j in range(1, n + 1):
    ar.step()
    ma, mb = ar.last
    if hands: print("\n".join(scene(a, b, ma, mb, ar.said)) + "\n")
    elif each: print(f"{j:6}  {ma:8} {mb:8}  {ar.said}")
  st = ar.stats()
  print(json.dumps(st, indent=1) if as_json else report(st))

TEMPLATE = '''"""One line: what this strategy does (shown in the TUI and rps.py -list)."""
def play(me, them):
  # me, them: lists of moves so far, oldest first
  return "rock"            # or "paper" / "scissors"
'''

def edit(name):
  "Open a strategy in $EDITOR; a new name starts from a template."
  path = os.path.join(DIR, name + ".py")
  if not os.path.exists(path): open(path, "w").write(TEMPLATE)
  ed = os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi"
  subprocess.call(shlex.split(ed) + [path])

# -- command line: see cli.py -----------------------------------------------
the = o(a="human", b="rand", games=1000, seed=1, each=False, hands=False,
        json=False, name="mine")

def seed():
  "the.seed, or for 'random' a fresh one, printed so the run can be replayed."
  if the.seed != "random": return the.seed
  n = random.SystemRandom().randrange(10**6)
  print(f"seed {n}", file=sys.stderr)
  return n

def known(*names):
  "Stop, listing the strategies, unless every name is one."
  ok = [os.path.basename(p)[:-3] for p in strategies()]
  if bad := [x for x in names if x not in ok]:
    sys.exit(f"unknown strategy {bad[0]!r}; choose from {', '.join(ok)}")

def eg_play():
  "you vs strategy b: type r, p or s (then Enter); q quits"
  known(the.b); random.seed(seed()); play(the.b)

def eg_match():
  "a vs b, for `games` games; prints the stats (-each, -hands, -json)"
  known(the.a, the.b)
  match(the.a, the.b, the.games, seed(), the.each, the.hands, the.json)

def eg_league():
  "every strategy vs every other: net win % of row vs column (-json)"
  n, sd = the.games, seed()
  names, net, avg = league(n, sd)
  if the.json: return print(json.dumps(dict(
      net={f"{a} vs {b}": v for (a, b), v in net.items()}, average=avg), indent=1))
  print(f"net win % of row vs column ({n} games, seed {sd})")
  print(" " * 11 + "".join(f"{b[:8]:>9}" for b in names) + "    average")
  for a in sorted(names, key=lambda a: -avg[a]):
    print(f"{a[:10]:10} " + "".join(f"{net[a, b]:9.0f}" for b in names) + f"   {avg[a]:+7.1f}")

def eg_list():
  "the strategies, and any that are broken"
  for bot in Arena(1).bots.values():
    bot.move([], [])                                    # loads it
    print(f"{bot.name:12} {'BROKEN: ' + bot.err if bot.err else bot.doc}")

def eg_tui():
  "the full-screen arena, a vs b (keys: see rpsui.py, or its menu bar)"
  known(the.a, the.b)
  import rpsui                         # only now: the model never needs curses
  rpsui.start(seed(), the.a, the.b)

def eg_edit():
  "open strategy `name` in $EDITOR (a new name starts from a template)"
  edit(the.name)

if __name__ == "__main__": cli(the, globals())
