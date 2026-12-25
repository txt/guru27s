#!/usr/bin/env python3 -B
# activetui.py : watch two of active.py's strategies label rows; then
# judge them. Left: the data sets. Right: strategy A, over strategy B.
# Middle, top: the run now, for the side in focus (the data's focus
# shows A): a baseline (the middle of every column: it never changes);
# the best row its labels find in the rows held out; the row it will
# label next; the rows labelled so far, best (green) before rest (red).
# Watch a few labels; then speed up. Middle, below: for each side, this
# round's runs (one win per seed, as each ends) and, once -repeats runs
# are in, their mean (the runs go, the mean stays, the run stops); then
# the verdict: are A and B the same, or is one better? All the learning
# is active.py's; this file only draws and reads keys.
#  pick   tab: A, B, data   up/down (k/j) picks one: the duel restarts
#  run    space starts, pauses a round      + faster      - slower
#  redo   r reset: the same duel again    s S next, last seed    q quit
# usage: python3 active.py --tui   (or activetui.py; -file F picks the csv)
import curses, inspect, os, sys, textwrap
from types import SimpleNamespace as o

sys.path.insert(0, os.path.dirname(os.path.dirname(
                     os.path.abspath(__file__))))    # src/ holds tui
from tui import CYAN, GREEN, MAGENTA, RED, YELLOW, box, put, run, small

A    = None                          # the active.py module: set by start()
MS   = 200                           # at the start: a label every MS ms
MENU = (" tab A/B/data  ↑↓ pick  space run  +- speed  r reset"
        "  s S seed  q quit")

# -- model : active.py's duel, plus what only the screen cares about ------
def Ui():
  return fresh(o(d=None, at=0, auto=False, ms=MS, v="",
                 names=list(A.HOWS), files=A.files(A.the.file),
                 pick=[A.the.how, A.the.vs]))

def fresh(ui):
  "Start the duel again, from -seed."
  t = A.the; ui.auto, ui.v = False, ""
  ui.d = A.Duel(t.file, ui.pick, t.seed, t.init, t.budget, t.check)
  return ui

def step(lst, x, n):
  "The item n after x in lst, wrapping; the first, if x is not there."
  return lst[(lst.index(x) + n) % len(lst)] if x in lst else lst[0]

def pick(ui, n):
  "Step n on in the list in focus (A, B or data); the duel restarts."
  if ui.at == 2: A.the.file = step(ui.files, A.the.file, n)
  else: ui.pick[ui.at] = step(ui.names, ui.pick[ui.at], n)
  fresh(ui)

def tick(ui):
  "Between keys: if running, a label for each side. True = redraw."
  if ui.auto:
    d = ui.d; n = len(d.wins[0]); A.more(d)
    if n < len(d.wins[0]) and len(d.wins[0]) % A.the.repeats == 0:
      ui.v, ui.auto = A.verdict(d.hows, d.wins), False  # round over: stop
    return True

def press(scr, ui, k):
  "One key: change the state. False = quit."
  ch = chr(k) if 0 < k < 256 else "\0"
  if ch == "q": return False
  if k == curses.KEY_DOWN or ch == "j": pick(ui, 1)
  elif k == curses.KEY_UP or ch == "k": pick(ui, -1)
  elif ch == "\t": ui.at = (ui.at + 1) % 3
  elif ch == "r": fresh(ui)
  elif ch in "sS": A.the.seed += 1 if ch == "s" else -1; fresh(ui)
  elif ch == " ": ui.auto = not ui.auto
  elif ch in "+=-":
    ui.ms = max(1, min(2000, ui.ms * 2 if ch == "-" else ui.ms // 2))
    scr.timeout(ui.ms)
  return True

# -- views : each pane's lines, as (text, colour) -------------------------
def cell(v): return f"{round(v, 2):g}" if type(v) is float else str(v)

def grid(rows):
  "Rows of cells (strings) as lines, each column as wide as it needs."
  ws = [max(map(len, col)) for col in zip(*rows)]
  return ["  ".join(s.rjust(w) for s, w in zip(r, ws)) for r in rows]

def nums(what, xs, width, c):
  "A name, then numbers, wrapped to the width: lines of one colour."
  s = what + " ".join(f"{x:.0f}" for x in xs)
  return [(s, c) for s in textwrap.wrap(
            s, width, subsequent_indent=" " * len(what))]

def score(ui, width):
  "Each side: past rounds' means, this round's runs. Then the verdict."
  n, out = A.the.repeats, []
  for i, wins in enumerate(ui.d.wins):
    full = len(wins) // n * n
    means = [A.mean(wins[j:j + n]) for j in range(0, full, n)]
    out += (nums("AB"[i] + " means ", means, width, CYAN)[:1] +
            nums("  runs  ", wins[full:], width, YELLOW) + [("", 0)])[:3]
  say = ("no round finished yet" if not ui.v else
         "A and B are the SAME" if ui.v == "same" else
         f"{'AB'[ui.d.hows.index(ui.v)]} ({ui.v}) is BETTER")
  return out + [(say, GREEN if "BETTER" in say else YELLOW)]

def watch(ui, i):
  "One side's run now: baseline; found in test; next; then the labelled."
  d = ui.d; s = d.now[i]; c = d.tbl.cols; ats = [*c.y, *c.x]
  lab = A.clone(d.tbl, s.done)                   # all it knows about y
  def line(tag, row, t=lab):
    "A row's cells: d2h (as table t sees it), goals, x. No t: goals '?'."
    return [tag, f"{A.disty(t, row):.2f}" if t else "?"] + [
      cell(row[at]) if t or at in c.x else "?" for at in ats]
  base = line("base", d.base, d.tbl)             # its goals: as ints
  base[2:2 + len(c.y)] = [str(round(d.base[at])) for at in c.y]
  nxt = (line("next", s.next, None) if s.next else
         ["next"] + [""] * (len(ats) + 1))         # budget spent
  rows = ([["", "d2h"] + [c.names[at] for at in ats],
           base, line("found", s.found), nxt] +
          [line("best", r) for r in s.best.rows] +
          [line("rest", r) for r in s.rest.rows])
  hues = ([0, MAGENTA, YELLOW, CYAN] + [GREEN] * len(s.best.rows) +
          [RED] * len(rows))
  return list(zip(grid(rows), hues))

# -- drawing --------------------------------------------------------------
def name(f): return os.path.basename(f)[:-4]

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if small(scr, 20, 76): return
  h -= 1; pw = 12; dw = 16; mw = w - pw - dw     # A and B, data, middle
  ah = h // 2; sh = 9                            # A's height, the score's
  t = A.the; d = ui.d; data = list(map(name, ui.files))
  for i, (y, x, hh, ww, title, lst, now) in enumerate([
      (0, w - pw, ah, pw, "A", ui.names, ui.pick[0]),
      (ah, w - pw, h - ah, pw, "B", ui.names, ui.pick[1]),
      (0, 0, h, dw, "data", data, name(t.file))]):
    box(scr, y, x, hh, ww, title + " ↑↓" * (i == ui.at),
        [(s, 0) for s in lst], lst.index(now) if now in lst else None)
  i = ui.at % 2; s = d.now[i]                    # the side to watch
  code = " ".join(inspect.getsource(A.HOWS[ui.pick[i]]).split())
  box(scr, 0, dw, h - sh, mw,
      f"{'AB'[i]}: {ui.pick[i]}, seed {d.seed}, {len(s.done)} of "
      f"{t.budget} labels, win {d.win(s.found):.0f}",
      [(code, 0)] + watch(ui, i))
  lo = t.seed + len(d.wins[0]) // t.repeats * t.repeats
  box(scr, h - sh, dw, sh, mw,
      f"round {(lo - t.seed) // t.repeats + 1}: seeds {lo} to "
      f"{lo + t.repeats - 1}, {'running' if ui.auto else 'paused'}"
      f", {ui.ms} ms", score(ui, mw - 4))
  put(scr, h, 0, MENU.ljust(w), curses.A_REVERSE)
  scr.refresh()

# -- main -----------------------------------------------------------------
def start(a):
  "Run the screen on module a (active.py --tui calls this)."
  global A; A = a
  run(Ui, draw, press, tick=tick, ms=MS)

if __name__ == "__main__":
  import active                      # same settings as active.py
  sys.argv.append("--tui"); active.cli(active.the, vars(active))
