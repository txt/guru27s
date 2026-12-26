#!/usr/bin/env python3 -B
# tui.py : watch two sorters sort; then judge them. The screen is the
# one every duel shares (../screen.py lists its keys); this file adds
# the view: the list as bars (as wide as fit), with ^ under the two
# items it will compare next; green once sorted.
# usage: python3 tui.py   (or plugins.py --tui; -n N sets how many items)
import sys
import core                                     # core finds src/ for us
import screen
from screen import GREEN, YELLOW, bars

def view(ui, i, h, w):
  "A list as bars; under them, ^ at the next pair. Green once sorted."
  s = ui.d.now[i]; n = len(s.a); wide = max(1, w // n)
  marks = "".join(" ^"[k in (s.pair or ())] * wide for k in range(n))
  return (f"{s.n} compares" + ", sorted" * (not s.pair),
          [(row, 0 if s.pair else GREEN)
           for row in bars(s.a, h - 1, n, wide)] + [(marks, YELLOW)])

def start(the, make): screen.start(the, make, view)

if __name__ == "__main__":
  import plugins                     # same command line as plugins.py
  sys.argv.append("--tui"); plugins.main()
