#!/usr/bin/env python3 -B
# activetui.py : a browser for active.py. Left: the strategies (the
# files in strategies/); under them, our run so far. Right: the chosen
# strategy's file; the rows labelled so far, best first; and the bets:
# the unlabelled rows, the one to label next on top. All the learning
# is active.py's; this file only draws and reads keys.
#  pick   up/down (k/j) a strategy: it re-scores the bets at once
#  edit   enter opens its file in -editor; save, exit: the run restarts
#  label  space labels the lit bet   [ ] light another   g go: to budget
#  see    p peek: every bet's true win (which the learner never sees)
#  redo   r the same run again     s a new seed     q quit
# usage: python3 active.py --tui   (or activetui.py; -file F picks the csv)
import curses, os, shlex, subprocess, sys, textwrap
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds tui
from tui import CYAN, GREEN, RED, YELLOW, box, put, run, small

A    = None                          # the active.py module: set by start()
MENU = (" ↑↓ how  enter edit  space label  [ ] bet  g go  p peek"
        "  r redo  s seed  q quit")

# -- model : active.py's run, plus what only the screen cares about -------
def Ui(): return fresh(o(m=None, at=0, peek=False, err=""))

def call(ui, f, *args):
  "Ask active.py for a run. If a strategy's file fails, keep its error."
  try: ui.m, ui.err = f(*args), ""
  except Exception as e: ui.err = f"{type(e).__name__}: {e}"

def fresh(ui):
  "(Re)read strategies/; start a run of the chosen one."
  t = A.the; ui.at, ui.hows = 0, A.hows()
  if t.how not in ui.hows: t.how = ui.hows[0]
  ui.text = open(A.path(t.how)).read()
  call(ui, A.Lab, t.file, t.seed, t.start, t.budget, t.how)
  return ui

def pick(ui, d):
  "Step d strategies on. The new one re-scores the bets of our run."
  t = A.the; t.how = ui.hows[(ui.hows.index(t.how) + d) % len(ui.hows)]
  ui.at, ui.text = 0, open(A.path(t.how)).read()
  if ui.m: call(ui, A.switch, ui.m, t.how)
  else: call(ui, A.Lab, t.file, t.seed, t.start, t.budget, t.how)

def edit(scr, ui):
  "Step aside; edit the chosen strategy's file; come back and rerun."
  curses.endwin()
  subprocess.call(shlex.split(A.the.editor) + [A.path(A.the.how)])
  scr.refresh(); fresh(ui)

def press(scr, ui, k):
  "One key: change the state. False = quit."
  ch = chr(k) if 0 < k < 256 else "\0"
  if ch == "q": return False
  if k == curses.KEY_DOWN or ch == "j": pick(ui, 1)
  elif k == curses.KEY_UP or ch == "k": pick(ui, -1)
  elif k == curses.KEY_ENTER or ch in "\n\r": edit(scr, ui)
  elif ch == "r": fresh(ui)
  elif ch == "s": A.the.seed += 1; fresh(ui)
  elif ch == "p": ui.peek = not ui.peek
  elif ui.err: pass                  # no run to act on
  elif ch in "[]": ui.at += 1 if ch == "]" else -1
  elif ch == "g": call(ui, A.go, ui.m); ui.at = 0
  elif ch == " " and ui.m.bets:
    call(ui, A.label, ui.m, ui.m.bets[ui.at][3]); ui.at = 0
  return True

# -- views : each pane's lines, as (text, colour) -------------------------
def cell(v): return f"{round(v, 2):g}" if type(v) is float else str(v)

def grid(rows):
  "Rows of cells (strings) as lines, each column as wide as it needs."
  ws = [max(map(len, col)) for col in zip(*rows)]
  return ["  ".join(s.rjust(w) for s, w in zip(r, ws)) for r in rows]

def spark(wins):
  "One bar per win, on a fixed scale: 0 (or less) to 100."
  return "".join("▁▂▃▄▅▆▇█"[int(7 * max(0, min(100, w)) / 100)]
                 for w in wins)

def status(ui):
  "Our run so far: labels spent, the win now, each win on the way."
  m = ui.m
  return [(f"labels  {len(m.done)} of {m.budget}", 0),
          (f"win     {m.wins[-1]:.0f}", YELLOW), (spark(m.wins), YELLOW),
          ("", 0), ("100 = the best row", 0), ("  0 = an average row", 0)]

def labelled(ui):
  "Labelled rows, best first: d2h, the goals, then the x values."
  m, c = ui.m, ui.m.tbl.cols; ats = [*c.y, *c.x]
  lines = grid([["", "d2h"] + [c.names[at] for at in ats]] +
               [[" *"[r is m.done[-1]], f"{A.disty(m.lab, r):.2f}"] +
                [cell(r[at]) for at in ats]
                for r in m.best.rows + m.rest.rows])
  return [(lines[0], CYAN)] + [(s, GREEN * (j < len(m.best.rows)))
                               for j, s in enumerate(lines[1:])]

def bets(ui, n):
  "The top n bets: each one's score, then its x values."
  m, c = ui.m, ui.m.tbl.cols
  rows = [["score"] + ["win"] * ui.peek + [c.names[at] for at in c.x]]
  for score, _, _, row in m.bets[:n]:
    rows += [[f"{score:.3g}"] + [f"{A.win(m, row):.0f}"] * ui.peek +
             [cell(row[at]) for at in c.x]]
  lines = grid(rows)
  return [(lines[0], CYAN)] + [
    (s, GREEN * (ui.peek and A.win(m, bet[3]) > m.wins[-1]))
    for s, bet in zip(lines[1:], m.bets)]

# -- drawing --------------------------------------------------------------
def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if small(scr, 20, 80): return
  h -= 1; lw = 24; rw = w - lw; ph = h - 8           # the picker's height
  text = [(s, 0) for s in ui.text.rstrip().split("\n")]
  th = min(len(text), 6) + 2                         # the file's height
  box(scr, 0, 0, ph, lw, "strategies", [(how, 0) for how in ui.hows],
      ui.hows.index(A.the.how))
  box(scr, 0, lw, th, rw, A.the.how + ".py", text)
  if ui.err:
    box(scr, ph, 0, 8, lw, "run")
    box(scr, th, lw, h - th, rw, "error",
        [(s, RED) for s in textwrap.wrap(ui.err, rw - 4)])
  else:
    bh = min(9, (h - th) // 2)                       # the bets' height
    ui.at = max(0, min(ui.at, len(ui.m.bets) - 1, bh - 4))
    box(scr, ph, 0, 8, lw, "run", status(ui))
    box(scr, th, lw, h - th - bh, rw, "labelled, best first",
        labelled(ui))
    box(scr, h - bh, lw, bh, rw, "bets: next to label" +
        " (peek: true win)" * ui.peek, bets(ui, bh - 3), ui.at + 1)
  put(scr, h, 0, MENU.ljust(w), curses.A_REVERSE)
  scr.refresh()

# -- main -----------------------------------------------------------------
def start(a):
  "Run the screen on module a (active.py --tui calls this)."
  global A; A = a
  run(Ui, draw, press)

if __name__ == "__main__":
  import active                      # same settings as active.py
  sys.argv.append("--tui"); active.cli(active.the, vars(active))
