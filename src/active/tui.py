#!/usr/bin/env python3 -B
# tui.py : watch two strategies label rows; then judge them. The screen
# is the one every duel shares (../screen.py lists its keys); this file
# adds the view: the strategy's code; a baseline (the middle of every
# column: it never changes); the best row its labels find in the rows
# held out; the row it will label next; then the rows labelled so far,
# best (green) before rest (red).
# usage: python3 tui.py   (or plugins.py --tui; -data D picks the csv)
import inspect, sys
from core import the                            # core finds src/ for us
import screen
from screen import CYAN, GREEN, MAGENTA, RED, YELLOW
from data import clone, disty

def cell(v): return f"{round(v, 2):g}" if type(v) is float else str(v)

def grid(rows):
  "Rows of cells (strings) as lines, each column as wide as it needs."
  ws = [max(map(len, col)) for col in zip(*rows)]
  return ["  ".join(s.rjust(w) for s, w in zip(r, ws)) for r in rows]

def view(ui, i, h, w):
  "The strategy; a baseline; found in test; next; then the labelled."
  task, d = ui.task, ui.d; s = d.now[i]; tbl = task.tbl
  c = tbl.cols; ats = [*c.y, *c.x]
  lab = clone(tbl, s.done)                       # all it knows about y
  def line(tag, row, t=lab):
    "A row's cells: d2h (as table t sees it), goals, x. No t: goals '?'."
    return [tag, f"{disty(t, row):.2f}" if t else "?"] + [
      cell(row[at]) if t or at in c.x else "?" for at in ats]
  base = line("base", task.base, tbl)            # its goals: as ints
  base[2:2 + len(c.y)] = [str(round(task.base[at])) for at in c.y]
  nxt = (line("next", s.next, None) if s.next else
         ["next"] + [""] * (len(ats) + 1))         # budget spent
  found = task.found(s)
  rows = ([["", "d2h"] + [c.names[at] for at in ats],
           base, line("found", found), nxt] +
          [line("best", r) for r in s.best.rows] +
          [line("rest", r) for r in s.rest.rows])
  hues = ([0, MAGENTA, YELLOW, CYAN] + [GREEN] * len(s.best.rows) +
          [RED] * len(rows))
  code = " ".join(inspect.getsource(task.hows[d.hows[i]]).split())
  return (f"{len(s.done)} of {the.budget} labels, "
          f"win {task.win(found):.0f}",
          [(code, 0)] + list(zip(grid(rows), hues)))

def start(the, make): screen.start(the, make, view)

if __name__ == "__main__":
  import plugins                     # same command line as plugins.py
  sys.argv.append("--tui"); plugins.main()
