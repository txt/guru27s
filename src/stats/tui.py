#!/usr/bin/env python3 -B
# tui.py : put two samples to two tests; then judge the tests. The
# screen is the one every duel shares (../screen.py lists its keys);
# this file adds the view: this seed's two samples, as histograms on
# one scale; under them, what A and B say of them.
# usage: python3 tui.py   (or plugins.py --tui; -n N sets sample size)
import sys
from core import hist, spread, the              # core finds src/ for us
import screen
from screen import CYAN, MAGENTA, YELLOW, bars
from lib import mean

BINS = 30                            # slots in each histogram

def view(ui, i, h, w):
  "This seed's samples as histograms on one scale; what each test says."
  d = ui.d; s = d.now[i]
  lo, hi = the.mid - 4 * the.sd, the.mid + 4 * the.sd
  hs = [hist(vs, BINS, lo, hi) for vs in (s.xs, s.ys)]
  out = []
  for tag, name, vs, hh, c in zip("XY", (the.x, the.y), (s.xs, s.ys), hs,
                                  (CYAN, MAGENTA)):
    out += [(row, c) for row in bars(hh, (h - 3) // 2, max(map(max, hs)),
                                     max(1, w // BINS))]
    out += [(f"{tag} {name:8} mean {mean(vs):5.1f}, "
             f"sd {spread(vs):4.1f}", c)]
  return (f"{the.n} numbers each", out + [("   ".join(
    f"{'AB'[j]} {how} says {'DIFFERENT' if now.cost else 'same'}"
    for j, (how, now) in enumerate(zip(d.hows, d.now))), YELLOW)])

def start(the, make): screen.start(the, make, view)

if __name__ == "__main__":
  import plugins                     # same command line as plugins.py
  sys.argv.append("--tui"); plugins.main()
