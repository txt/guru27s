#!/usr/bin/env python3 -B
# tui.py : two screens. The model is plugins.py's, the sums are core.py's;
# this file only draws and reads keys.
# 1. The duel (--tui): watch two methods pin a project's drivers; then
# judge them. The screen is the one every duel shares (../screen.py lists
# its keys); this file adds the view: the project's size; its goals now;
# then every driver, and the ratings it may still take (digits; a dot is
# a legal rating that is ruled out). * marks a pin inside the project's
# own range; ! marks a pin outside it (a drastic change).
# 2. By hand (--hand): you pin the drivers. Left: every driver. Right:
# the project as it is (baseline), under each of the model's named
# changes, and under your pins (YOU): each goal's median, then d2h,
# which scores them all (0 = best); best first.
#  pick  up/down (k/j) a driver       p next project     m next model
#  pin   left/right (h/l), or 1 to 6: fix the driver at one rating
#        green: inside the project's range. red: outside it (drastic)
#        (a driver with many ratings moves in tens)
#  free  space this driver     r all of them
#  try   c the next named change, as pins     q quit
# usage: python3 tui.py   (the duel; or plugins.py --tui)
#        python3 tui.py -model ai --hand
import curses, sys, textwrap
from types import SimpleNamespace as o
from core import the, moves, runs, spans, row, heading, line   # finds src/
import screen
from screen import CYAN, GREEN, RED, YELLOW, box, put, run, small

MENU = (" ↑↓ pick  ←→ 1-6 pin  space free  r reset  c change"
        "  p project  m model  q quit")

# -- duel : the view of one run, for the screen that every duel shares ----
def wide(lo, hi): return hi - lo > 5

def ratings(lo, hi, a, b):
  "A mark per rating, 1 to 6: itself, if still allowed; a dot, if legal."
  return [str(v) if a <= v <= b else "·" if lo <= v <= hi else " "
          for v in range(1, 7)]

def view(ui, i, h, w):
  "Size; goals; then each driver (* pinned; ! pinned outside its range)."
  s = ui.d.now[i]; now = s.base | s.pins
  size, cells = [], []
  for k, (lo, hi) in s.m.drivers.items():
    a, b = now[k]
    if wide(lo, hi): size += [f"{k} {a}..{b}" if a < b else f"{k} {a}"]
    else:
      inside = s.base[k][0] <= a <= s.base[k][1]
      cells += [f"{k:6}" + "".join(ratings(lo, hi, a, b)) +
                (" " if k not in s.pins else "*" if inside else "!")]
  cols = max(1, w // 14); rows = -(-len(cells) // cols)
  grid = [" ".join(cells[r::rows]) for r in range(rows)]
  goals = "  ".join(f"{g} {v:,.0f}" for g, v in zip(s.goals, s.row[4]))
  return (f"step {s.n}, {len(s.pins)} pinned, d2h {s.row[0]:.2f}",
          [("  ".join(size), 0), (goals, CYAN)] + [(g, 0) for g in grid])

def start(the, make): screen.start(the, make, view)

# -- hand : a model, a project, its named changes, and your pins ----------
def Ui(models, name):
  return load(o(models=models), list(models).index(name))

def load(ui, n):
  "A (new) model: start at its first driver, and its first project."
  ui.model = n % len(ui.models)
  ui.kind = list(ui.models)[ui.model]
  ui.m = ui.models[ui.kind]()
  ui.at = ui.proj = ui.change = 0
  return fresh(ui)

def fresh(ui):
  "A (new) project: score it as is, and under every named change."
  m = ui.m
  ui.name = list(m.projects)[ui.proj]
  ui.base = m.drivers | m.usual | m.projects[ui.name]
  got = {k: runs(m, ui.base | change, the.n, the.seed)
         for k, change in moves(m).items()}
  ui.span = spans(got)
  ui.rows = [row(k, rs, ui.span) for k, rs in got.items()]
  return you(ui, {})

def you(ui, pins):
  "Score the project under these pins."
  ui.pins = pins
  ui.you = row("YOU", runs(ui.m, ui.base | pins, the.n, the.seed),
               ui.span)
  return ui

def pin(ui, d=0, v=None):
  "Fix the driver at the cursor: at rating v, or d steps from where it is."
  k = list(ui.base)[ui.at]; lo, hi = ui.m.drivers[k]
  step = 10 if wide(lo, hi) else 1
  if v is not None: v *= step
  elif k in ui.pins: v = ui.pins[k][0] + d * step
  else: v = ui.base[k][d > 0]        # first, to an end of its own range
  v = max(lo, min(hi, v))
  you(ui, ui.pins | {k: (v, v)})

def press(scr, ui, k):
  "Act on key k; false means quit."
  n, m = len(ui.base), ui.m
  if k in (ord("q"), 27): return False
  if   k in (curses.KEY_UP, ord("k")):    ui.at = (ui.at - 1) % n
  elif k in (curses.KEY_DOWN, ord("j")):  ui.at = (ui.at + 1) % n
  elif k in (curses.KEY_LEFT, ord("h")):  pin(ui, -1)
  elif k in (curses.KEY_RIGHT, ord("l")): pin(ui, 1)
  elif ord("1") <= k <= ord("6"):         pin(ui, v=k - ord("0"))
  elif k == ord("r"): you(ui, {})
  elif k == ord(" "):
    you(ui, {key: v for key, v in ui.pins.items()
             if key != list(ui.base)[ui.at]})
  elif k == ord("c"):
    ui.change = (ui.change + 1) % len(moves(m))
    you(ui, dict(list(moves(m).values())[ui.change]))
  elif k == ord("p"):
    ui.proj = (ui.proj + 1) % len(m.projects); fresh(ui)
  elif k == ord("m"): load(ui, ui.model + 1)
  return True

# -- hand : its view: the drivers; then the report ------------------------
def drivers(ui):
  "A line per driver: the ratings it may take now; coloured, if pinned."
  out, now = [], ui.base | ui.pins
  for k, (lo, hi) in ui.m.drivers.items():
    a, b = now[k]
    if wide(lo, hi): s = f"{a}..{b}" if a < b else str(a)
    else: s = " ".join(ratings(lo, hi, a, b))
    inside = ui.base[k][0] <= a <= ui.base[k][1]
    out += [(f"{k:6} {s}", (GREEN if inside else RED) * (k in ui.pins))]
  return out

def report(ui, w):
  "Every change, and yours, best first; then how yours differs."
  goals = list(ui.span)
  out = [(heading(ui.span), CYAN)]
  for r in sorted(ui.rows + [ui.you]):
    out += [(line(r, w - 16 - 8 * len(goals)), YELLOW * (r[3] == "YOU"))]
  base = [r for r in ui.rows if r[3] == "baseline"][0]
  diff = [f"{g} {100 * (y - b) / b:+.0f}%"
          for g, y, b in zip(goals, ui.you[4], base[4]) if b]
  pins = [f"{k}={v}" for k, (v, _) in ui.pins.items()]
  out += [("", 0), ("against baseline:", YELLOW),
          ("  " + "  ".join(diff), YELLOW), ("", 0)]
  return out + [(s, 0) for s in textwrap.wrap(
                  "pins: " + (" ".join(pins) or "none"), w)]

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if small(scr, 20, 80): return
  h -= 1; lw = 23
  box(scr, 0, 0, h, lw, f"{ui.kind}: {ui.name}", drivers(ui), ui.at)
  box(scr, 0, lw, h, w - lw, f"{the.n} runs each; d2h: 0 is best",
      report(ui, w - lw - 4))
  put(scr, h, 0, MENU.ljust(w), curses.A_REVERSE)
  scr.refresh()

# -- main -----------------------------------------------------------------
def hand(models, name):
  "Run the by-hand screen on models[name] (plugins.py --hand does this)."
  def new(): return Ui(models, name)
  run(new, draw, press)

if __name__ == "__main__":
  import plugins                     # same command line as plugins.py
  if not [a for a in sys.argv[1:] if a.startswith("--")]:
    sys.argv.append("--tui")
  plugins.main()
