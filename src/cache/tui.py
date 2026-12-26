#!/usr/bin/env python3 -B
# tui.py : watch two policies run a cache; then judge them. The screen
# is the one every duel shares (../screen.py lists its keys); this file
# adds the view: the request, and if it hit (green) or missed (red: an
# item gave way; yellow: the new item was not let in); the requests to
# come; then the slots, one a column, with all that a policy may ask of
# each: its item, when it came in (born), when it was last asked for
# (used), how often (uses). A ^ marks the slot that hit, or gave way.
# usage: python3 tui.py   (or plugins.py --tui; -size N sets the slots)
import sys
from core import the                            # core finds src/ for us
import screen
from screen import CYAN, GREEN, RED, YELLOW

def view(ui, i, h, w):
  "The request and its fate; what comes next; the slots, as columns."
  s = ui.d.now[i]
  def row(tag, cells):
    return f"{tag:5}" + "".join(f"{c:>5}" for c in cells)
  say, c = (("HIT", GREEN) if s.hit else
            ("MISS: not let in", YELLOW) if s.at is None else
            (f"MISS: into slot {s.at}", RED))
  marks = ["^" * (j == s.at) for j in range(len(s.slots))]
  return (f"{s.misses} misses in {s.n} of {the.n}",
          [(f"ask for item {s.x}: {say}", c),
           (row("next", s.trace[s.n:s.n + (w - 5) // 5]), CYAN),
           ("", 0),
           (row("slot", range(len(s.slots))), 0)] +
          [(row(k, [getattr(t, k) for t in s.slots]), 0)
           for k in ["item", "born", "used", "uses"]] +
          [(row("", marks), c)])

def start(the, make): screen.start(the, make, view)

if __name__ == "__main__":
  import plugins                     # same command line as plugins.py
  sys.argv.append("--tui"); plugins.main()
