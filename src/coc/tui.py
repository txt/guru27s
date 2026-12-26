#!/usr/bin/env python3 -B
# tui.py : change a project by hand, and see what that does. Left: every
# driver of the project: digits are the ratings it may take; dots are
# legal ratings that it may not (a driver with many ratings shows as
# lo..hi). Right: the project as it is (baseline), under each of the
# model's named changes, and under your changes (YOU): each goal's
# median, then d2h, which scores them all (0 = best); best first. The
# model is plugins.py's, the sums are core.py's; this file only draws
# and reads keys.
#  pick  up/down (k/j) a driver       p next project     m next model
#  pin   left/right (h/l), or 1 to 6: fix the driver at one rating
#        green: inside the project's range. red: outside it (drastic)
#        (a driver with many ratings moves in tens)
#  free  space this driver     r all of them
#  try   c the next named change, as pins     q quit
# usage: python3 plugins.py --tui   (or tui.py; -model M picks the model)
import curses, textwrap
from types import SimpleNamespace as o
from core import the, moves, runs, spans, row, heading, line   # finds src/
from screen import CYAN, GREEN, RED, YELLOW, box, put, run, small

MENU = (" ↑↓ pick  ←→ 1-6 pin  space free  r reset  c change"
        "  p project  m model  q quit")

# -- model : a model, a project, its named changes, and your pins ---------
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

def wide(lo, hi): return hi - lo > 5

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

# -- view : the drivers; then the report ----------------------------------
def drivers(ui):
  "A line per driver: the ratings it may take now; coloured, if pinned."
  out, now = [], ui.base | ui.pins
  for k, (lo, hi) in ui.m.drivers.items():
    a, b = now[k]
    if wide(lo, hi): s = f"{a}..{b}" if a < b else str(a)
    else:
      s = " ".join(str(v) if a <= v <= b else "·" if lo <= v <= hi
                   else " " for v in range(1, 7))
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
def start(models, name):
  "Run the screen on models[name] (plugins.py --tui calls this)."
  def new(): return Ui(models, name)
  run(new, draw, press)

if __name__ == "__main__":
  import sys, plugins                # same settings as plugins.py
  sys.argv.append("--tui"); plugins.main()
