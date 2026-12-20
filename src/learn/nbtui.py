#!/usr/bin/env python3 -B
# nbtui.py : a screen for nb.py. Left: a form holding one test row. Top
# right: the verdict. Bottom right: six views of it (why, card, change,
# plan, data, trust). nb.py learns from the train rows; the form steps
# through the test rows. All the reasoning is nb.py's services; this
# file only draws and reads keys (so another screen could use them too).
#  form  up/down (k/j) pick a cell     left/right (h/l) change its value
#        enter type a value   ? unknown   x lock (change, plan skip it)
#        u undo edits   N blank form   n/p next/previous row   g go to row
#  ask   tab or 1..6 pick a view   c the class we want   a apply changes
#  test  t test this row: flash right/wrong, then the next row
#        space auto-test on/off   +/- speed   T test all now   r reset
#  size  drag the border between panes (or < > for width, [ ] for height)
# usage: python3 nb.py -file F -tui    (or nbtui.py -file F)
import curses, locale, time
from types import SimpleNamespace as o

NB    = None                         # the nb.py module: set by start()
VIEWS = "why card change plan data trust".split()
SPEEDS = [2, 1, .5, .25, .1, 0]      # auto-test: seconds per row
MENU  = [" form: ↑↓ cell  ←→ value  enter type  ? unknown  x lock"
         "  u undo  N blank  n/p row  g goto",
         " ask: tab view  c want  a apply  │  test: t one  space auto"
         "  +/- speed  T all  r reset  │  drag borders  │  q quit"]
RED, GREEN, CYAN, YELLOW = 1, 2, 3, 4

# -- model : nb.py's model, plus what only the screen cares about ---------
def Ui(nb):
  ui = o(m=nb.model(), i=nb.the.row, cur=0, view=0, want=nb.the.want,
         locked=set(), plans={}, score={}, flash=None, due=0,
         running=False, speed=2,
         lw=None, vh=None, drag=None, geo=(44, 5))    # pane sizes
  return fresh(ui)

def fresh(ui):
  "(Re)load test row i into the form, dropping any edits."
  ui.i %= len(ui.m.test); ui.row = ui.m.test[ui.i][:]
  return ui

def mark(ui, pause=.6):
  "Test the form: flash right or wrong; tick() then moves on."
  if ui.row[ui.m.y] != "?":
    ui.flash = ui.score[ui.i] = NB.marks(ui.m, [ui.row])[0]
    ui.due = time.time() + pause

def tick(ui):
  "Often: end a flash, step to the next row, auto-test. True = redraw."
  if ui.flash is not None and time.time() >= ui.due:
    ui.flash = None
    if ui.i + 1 < len(ui.m.test): ui.i += 1; fresh(ui)
    else: ui.running = False
    if ui.running: mark(ui, SPEEDS[ui.speed])
    return True
  if ui.running and ui.flash is None:
    mark(ui, SPEEDS[ui.speed]); return True

def now(ui):
  "The verdict on the form (nb.py's), plus the column under the cursor."
  d = NB.verdict(ui.m, ui.row, ui.want); d.at = ui.m.ats[ui.cur]
  return d

def press(ui, k):
  "One key: change the state. False = quit."
  m, ats = ui.m, ui.m.ats; at = ats[ui.cur]
  ch = chr(k) if 0 < k < 256 else "\0"
  if ch == "q": return False
  if k == curses.KEY_UP or ch == "k": ui.cur = (ui.cur - 1) % len(ats)
  elif k == curses.KEY_DOWN or ch == "j": ui.cur = (ui.cur + 1) % len(ats)
  elif k in (curses.KEY_LEFT, curses.KEY_RIGHT) or ch in "hl":
    rs = NB.ranges(m, at)
    d = -1 if k == curses.KEY_LEFT or ch == "h" else 1
    j = rs.index(ui.row[at]) if ui.row[at] in rs else (len(rs), -1)[d > 0]
    ui.row[at] = rs[max(0, min(len(rs) - 1, j + d))]
  elif ch == "?": ui.row[at] = "?"
  elif ch == "x": ui.locked ^= {at}
  elif ch == "u": fresh(ui)
  elif ch in "np": ui.i += 1 if ch == "n" else -1; fresh(ui)
  elif ch == "c":
    ks = m.klasses; ui.want = ks[(ks.index(now(ui).want) + 1) % len(ks)]
  elif k == 9: ui.view = (ui.view + 1) % len(VIEWS)
  elif ch in "123456": ui.view = int(ch) - 1
  elif ch == "a": ui.row = NB.flip(m, ui.row, now(ui).want, ui.locked).row
  elif ch == "N": ui.row = ["?"] * len(ui.row)
  elif ch == "t": ui.running = False; mark(ui)
  elif ch == " ": ui.running = not ui.running
  elif ch == "T":
    ui.running = False; ui.score = dict(enumerate(NB.marks(m)))
  elif ch in "+=": ui.speed = min(len(SPEEDS) - 1, ui.speed + 1)
  elif ch in "-_": ui.speed = max(0, ui.speed - 1)
  elif ch == "r": ui.running = False; ui.score = {}
  elif ch in "<>": ui.lw = ui.geo[0] + (2 if ch == ">" else -2)
  elif ch in "[]": ui.vh = ui.geo[1] + (1 if ch == "]" else -1)
  return True

def mouse(ui, x, y, state):
  "Press on a border, drag, release: the border follows the mouse."
  lw, vh = ui.geo
  if state & curses.BUTTON1_PRESSED:
    ui.drag = ("lw" if abs(x - lw) < 2 else
               "vh" if x > lw and abs(y - vh) < 2 else None)
  if ui.drag: setattr(ui, ui.drag, x if ui.drag == "lw" else y)
  if state & curses.BUTTON1_RELEASED: ui.drag = None

# -- views : each asks nb.py one thing; returns lines of (text, colour) ---
def hue(p): return GREEN if p > 0 else RED if p < 0 else 0

def why(ui, d):
  a, b, votes = NB.whys(ui.m, ui.row, d.best, d.want)
  return [(f"{a} rather than {b}, cell by cell:", CYAN)] + [
    (f"  {p:+4d}  {NB.say(ui.m, at, v)}", hue(p)) for p, at, v in votes]

def card(ui, d, w=20):
  col, top = NB.column(ui.m, d.at, d.want)
  out = [(f"{ui.m.names[d.at]}: points for {d.want} (c changes class)",
          CYAN)]
  for lo, p in col:
    n = round(w * abs(p) / top)
    bar = f"{'.' * n:>{w}}|" if p < 0 else f"{'':{w}}|{'.' * n}"
    here = ">" if ui.row[d.at] == lo else " "
    out += [(f"{here} {NB.span(ui.m, d.at, lo):>14} {p:+4d} {bar}",
             hue(p))]
  return out

def change(ui, d):
  if d.want == d.best: return [(f"already {d.want} (c picks a class)", 0)]
  f = NB.flip(ui.m, ui.row, d.want, ui.locked)
  out = [(f"to become {d.want}:", CYAN)] + [
    (f"  {g:+4d}  {NB.say(ui.m, at, old)}  ->  {NB.span(ui.m, at, new)}",
     GREEN) for g, at, old, new in f.moves]
  out += [("", 0), ("that flips it (a applies it)" if f.ok else
                    "even so, it does not flip", 0 if f.ok else RED),
          (f"{f.seen} rows already have these values", RED * f.few)]
  return out + [("caveat: the card is off here (see trust)", RED)
                ] * bool(f.bad)

def plan(ui, d):
  key = (d.best, d.want, frozenset(ui.locked))
  if key not in ui.plans:            # slow, so remember each answer
    ui.plans[key] = NB.plan(ui.m, d.best, d.want, ui.locked)
  p = ui.plans[key]
  return [(f"{p.have} to {d.want}:", CYAN),
          (f"{p.flipped} of {p.rows} rows can flip. The changes they use:",
           0)] + [(f"  {k:5} rows  {NB.say(ui.m, at, new)}", 0)
                  for (at, new), k in p.moves]

def data(ui, d):
  a, ks = NB.about(ui.m), ui.m.klasses
  out = [(f"{a.train} train rows, {a.test} test rows, "
          f"{a.cols} columns ({a.card} on the card)", CYAN),
         ("  ".join(f"{k}: {n}" for k, n in a.sizes.items()), 0),
         ("", 0), (f"{ui.m.names[d.at]:>16} " +
                   "".join(f"{str(k)[:9]:>10}" for k in ks), CYAN)]
  return out + [(f"{NB.span(ui.m, d.at, lo):>16} " +
                 "".join(f"{n[k]:10}" for k in ks), 0)
                for lo, n in NB.stats(ui.m, d.at)]

DOUBT = dict(strange="this row is unlike the rows learned from",
             close="the top two classes are nearly tied")

def caveat(m, c, ink):
  return [(f"  {c.kl}: card says {c.says:.2f}, rows say {c.data:.2f}"
           f" (n={c.n})", ink),
          ("      " + " and ".join(NB.say(m, *x) for x in c.ranges), ink)]

def trust(ui, d):
  m, mine = ui.m, [x for reason, x in d.doubts if reason == "caveat"]
  out = [(f"{len(d.doubts)} reasons to doubt this verdict:"
          if d.doubts else "no reason found to doubt this verdict",
          CYAN)]
  for reason, x in d.doubts:
    out += (caveat(m, x, RED) if reason == "caveat" else
            [(f"  {DOUBT[reason]} ({x:.2f})", RED)])
  out += [("", 0),
          (f"all {len(m.bad)} caveats (card v rows differ):", CYAN)]
  for c in m.bad:
    if c not in mine: out += caveat(m, c, 0)
  return out

# -- drawing --------------------------------------------------------------
def put(scr, y, x, s, attr=0, width=None):
  "addstr that clips instead of crashing at the window's edge."
  h, w = scr.getmaxyx()
  if 0 <= y < h and 0 <= x < w:
    s = s[:max(0, min(width or w, w - x) - (y == h - 1))]
    try: scr.addstr(y, x, s, attr)
    except curses.error: pass

def ink(n, bold=False):
  try: return curses.color_pair(n) | (curses.A_BOLD if bold else 0)
  except curses.error: return 0      # no colours (e.g. under test)

def box(scr, y, x, h, w, title):
  put(scr, y, x, "┌" + "─" * (w - 2) + "┐")
  for j in range(1, h - 1):
    put(scr, y + j, x, "│"); put(scr, y + j, x + w - 1, "│")
  put(scr, y + h - 1, x, "└" + "─" * (w - 2) + "┘")
  put(scr, y, x + 2, f" {title} ", ink(CYAN, True))

def left(scr, ui, d, h, w):
  m, names = ui.m, ui.m.names
  edited = " (edited)" if ui.row != m.test[ui.i] else ""
  box(scr, 0, 0, h, w, f"test row {ui.i + 1} of {len(m.test)}{edited}")
  nw = max(len(names[at]) for at in m.ats)
  for j, at in enumerate(m.ats[:h - 6]):
    v = ui.row[at]; p = NB.pts(m, d.best, at, v)
    mark = " >"[j == ui.cur] + " x"[at in ui.locked]
    note = (f"{p:+4d}" if v != "?" else
            " ask" if d.asks and d.asks[0][1] == at else "")
    put(scr, j + 1, 1, f"{mark}{names[at]:{nw}} {NB.span(m, at, v):>13}",
        ink(YELLOW, True) if j == ui.cur else 0, w - 7)
    put(scr, j + 1, w - 6, f"{note:>4}", ink(hue(p)))
  put(scr, h - 4, 2, f"points for {d.best}:"[:w - 4], curses.A_DIM)
  put(scr, h - 3, 2, f"base {d.base:+d} + cells = {d.sum:+d}",
      curses.A_DIM, w - 3)
  n, ok = len(ui.score), sum(ui.score.values())
  put(scr, h - 2, 2, (f"tested {n} of {len(m.test)}: {ok} right "
                      f"({100 * ok // n}%)" if n else "t tests this row") +
      (f"  auto {SPEEDS[ui.speed]}s" if ui.running else ""),
      ink(YELLOW, True), w - 3)

def verdict(scr, ui, d, x, h, w):
  box(scr, 0, x, h, w, "verdict (the card's P, each class v the rest)")
  nw = min(24, max(len(str(k)) for _, k in d.ps)); bw = max(4, w - nw - 20)
  for j, (p, kl) in enumerate(d.ps[:h - 3]):
    n = round(bw * p)
    put(scr, j + 1, x + 2,
        f"{str(kl)[:nw]:{nw}} {'█' * n}{'░' * (bw - n)} {p:.2f}" +
        (" < want" if kl == d.want else ""),
        ink(GREEN, True) if kl == d.best else 0, w - 3)
  real = "unknown" if d.real == "?" else d.real
  why = {reason for reason, _ in d.doubts}
  put(scr, h - 2, x + 2, f"really {real}.  fits better than "
      f"{100 * d.odd:.0f}% of rows" +
      "  STRANGE ROW" * ("strange" in why) +
      "  TOO CLOSE TO CALL" * ("close" in why) +
      "  CAVEAT" * ("caveat" in why),
      ink(RED, True) if why else 0, w - 3)
  if ui.flash is not None:           # the test's result, loudly
    s = ("  RIGHT  " if ui.flash else
         f"  WRONG: said {d.best}, really {real}  ")
    put(scr, h - 2, x + 1, s.center(w - 2), curses.A_REVERSE |
        ink(GREEN if ui.flash else RED, True), w - 2)

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if h < 18 or w < 80:
    put(scr, 0, 0, f"need at least 80x18 (have {w}x{h})")
    return scr.refresh()
  d = now(ui); h -= 1                # panels sit above the 2 menu lines
  lw = max(26, min(w - 40, ui.lw or min(44, w // 2 - 2)))   # form's width
  vh = max(4, min(h - 6, ui.vh or min(len(d.ps), 6) + 3))   # verdict's
  ui.geo = lw, vh
  left(scr, ui, d, h - 1, lw); verdict(scr, ui, d, lw, vh, w - lw)
  tabs = " │ ".join(f"{j + 1} {v}" for j, v in enumerate(VIEWS))
  box(scr, vh, lw, h - 1 - vh, w - lw, VIEWS[ui.view])
  put(scr, vh, w - len(tabs) - 3, f" {tabs} ", curses.A_DIM)
  lines = globals()[VIEWS[ui.view]](ui, d)
  for j, (s, c) in enumerate(lines[:h - 3 - vh]):
    put(scr, vh + 1 + j, lw + 2, s, ink(c, c == CYAN), w - lw - 3)
  for j, s in enumerate(MENU):
    put(scr, h - 1 + j, 0, s.ljust(w), curses.A_REVERSE)
  scr.refresh()

def ask(scr, prompt):
  "Read one line in the menu bar."
  h, w = scr.getmaxyx()
  put(scr, h - 1, 0, f" {prompt} ".ljust(w), curses.A_REVERSE)
  curses.echo(); curses.curs_set(1); scr.timeout(-1)
  try: return scr.getstr(h - 1, len(prompt) + 2, 20).decode().strip()
  except curses.error: return ""
  finally: curses.noecho(); curses.curs_set(0); scr.timeout(30)

# -- main -----------------------------------------------------------------
def start(nb):
  "Run the screen on module nb (nb.py -tui calls this)."
  global NB; NB = nb
  locale.setlocale(locale.LC_ALL, "")
  try: curses.wrapper(main)
  except KeyboardInterrupt: pass
  finally: print("\033[?1002l", end="", flush=True)   # mouse: normal

def main(scr):
  curses.curs_set(0); curses.use_default_colors()
  for n, c in ((RED, curses.COLOR_RED), (GREEN, curses.COLOR_GREEN),
               (CYAN, curses.COLOR_CYAN), (YELLOW, curses.COLOR_YELLOW)):
    curses.init_pair(n, c, -1)
  curses.mouseinterval(0)            # report press and release apart
  curses.mousemask(curses.BUTTON1_PRESSED | curses.BUTTON1_RELEASED |
                   curses.REPORT_MOUSE_POSITION)
  print("\033[?1002h", end="", flush=True)    # and the drag in between
  put(scr, 0, 0, "learning..."); scr.refresh(); ui = Ui(NB)
  scr.timeout(30); dirty = True
  while True:
    if tick(ui) or dirty: draw(scr, ui)
    k = scr.getch(); dirty = k != -1
    if k == curses.KEY_MOUSE:
      try: _, x, y, _, state = curses.getmouse(); mouse(ui, x, y, state)
      except curses.error: pass
    elif k == ord("g"):
      if (v := ask(scr, "row:")).isdigit(): ui.i = int(v) - 1; fresh(ui)
    elif k in (10, 13, curses.KEY_ENTER):          # type the cell's value
      at = ui.m.ats[ui.cur]
      v = NB.cell(ui.m, at, ask(scr, f"{ui.m.names[at]}:"))
      if v is not None: ui.row[at] = v
    elif dirty and not press(ui, k): return

if __name__ == "__main__":
  import sys, nb                     # same settings as nb.py
  sys.argv.append("-tui"); nb.cli(nb.the, vars(nb))
