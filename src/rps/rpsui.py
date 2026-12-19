#!/usr/bin/env python3
# rpsui.py : rock-paper-scissors arena. Outer panels: the strategy for
# each hand. Middle top: the current game. Middle bottom: running stats.
#   left/right (h/l, tab) pick a hand   up/down (k/j) change its strategy
#   space run/pause   n one game   +/- speed   r reset   e edit in $EDITOR   q quit
#   s set seed   S new random seed       (all listed in the menu bar below)
# usage: python3 rps.py -a A -b B -tui   (or rpsui.py -a A -b B)
import curses, locale, os, random, shlex, subprocess, time
from rps import Arena, DIR, MOVES, W, leader_line, spark, scene as picture

SPEEDS = [1.0, .5, .25, .1, .05, .01, 0]     # secs/game; 0 = flat out
MENUS  = [" ←/→ hand │ ↑/↓ strategy │ space run/pause │ n step │ +/- speed │"
          " r reset │ s seed │ S new seed │ e edit │ q quit",   # widest first:
          " ←→ hand  ↑↓ strategy  spc run  n step  +- speed  r reset"
          "  s/S seed  e edit  q quit",                         # the menu bar
          " ←→hand ↑↓strat spc:run n:step +-:speed r:reset s/S:seed e:edit q:quit"]

class Ui(Arena):
  "The model, plus what only the screen cares about."
  def __init__(self, seed=1):
    self.focus, self.speed, self.running = "a", 3, False
    super().__init__(seed)

  def reset(self):
    super().reset()
    self.said = "space to start"

# -- drawing --------------------------------------------------------------
def put(scr, y, x, s, attr=0, width=None):
  "addstr that clips instead of crashing at the window's edge."
  h, w = scr.getmaxyx()
  if 0 <= y < h and 0 <= x < w:
    s = s[:max(0, min(width or w, w - x) - (y == h - 1))]
    try: scr.addstr(y, x, s, attr)
    except curses.error: pass

def box(scr, y, x, h, w, title, attr=0):
  put(scr, y, x, "┌" + "─" * (w - 2) + "┐", attr)
  for j in range(1, h - 1):
    put(scr, y + j, x, "│", attr); put(scr, y + j, x + w - 1, "│", attr)
  put(scr, y + h - 1, x, "└" + "─" * (w - 2) + "┘", attr)
  put(scr, y, x + 2, f" {title} ", curses.A_BOLD | attr)

def menu(scr, h, w):
  "Bottom bar: the keys, in the widest wording that fits."
  s = next((m for m in MENUS if len(m) < w), MENUS[-1])
  put(scr, h - 1, 0, s.ljust(w), curses.A_REVERSE)

def side(scr, ar, y, x, h, sw, who):
  "One hand's panel: every strategy, its pick marked. Lit when focused."
  col = curses.color_pair(1 if who == "a" else 2)
  focus, mine = ar.focus == who, getattr(ar, who)
  box(scr, y, x, h, sw, ("LEFT" if who == "a" else "RIGHT") + " HAND",
      col | curses.A_BOLD if focus else curses.A_DIM)
  for j, bot in enumerate(ar.bots.values()):
    attr = (curses.A_REVERSE | (col if focus else 0)) if bot is mine else 0
    if bot.err: attr |= curses.color_pair(3)
    put(scr, y + 1 + j, x + 1, ("▶ " if bot is mine else "  ") + bot.name.ljust(sw - 4),
        attr, width=sw - 2)

def scene(ar):
  if not ar.a: return ["no strategies in " + DIR]
  if not ar.last:
    return ["", ar.a.name.center(W) + "vs".center(8) + ar.b.name.center(W),
            "", ar.said.center(2 * W + 8)]
  ma, mb = ar.last                    # colour shows the winner; say only "draw"
  return picture(ar.a.name, ar.b.name, ma, mb, "draw" if ma == mb else " ")  # " ": same height

WIN, LOSE = 4, 3                               # colour pairs: green, red

def top(scr, ar, y, x, h, w):
  "The last game. Winner's side green, loser's red; a draw stays plain."
  box(scr, y, x, h, w, f"GAME {len(ar.results)}")
  rows = scene(ar)
  r = ar.results[-1] if ar.last else "d"
  ca, cb = {"a": (WIN, LOSE), "b": (LOSE, WIN), "d": (0, 0)}[r]
  y0, x0 = y + max(1, (h - len(rows)) // 2), x + max(1, (w - 2 * W - 8) // 2)
  room = lambda at: max(0, x + w - 1 - at)      # stay inside the box
  for j, s in enumerate(rows[:h - 2]):
    if ar.last:                                 # left half A, right half B
      put(scr, y0 + j, x0, s[:W], curses.color_pair(ca), width=room(x0))
      put(scr, y0 + j, x0 + W, s[W:W + 8], width=room(x0 + W))
      put(scr, y0 + j, x0 + W + 8, s[W + 8:], curses.color_pair(cb), width=room(x0 + W + 8))
    else: put(scr, y0 + j, x0, s, width=room(x0))

def bar(n, total, width):
  return "█" * round(width * n / total) if total else ""

def bottom(scr, ar, y, x, h, w):
  speed = "flat out" if SPEEDS[ar.speed] == 0 else f"{SPEEDS[ar.speed]:g}s/game"
  box(scr, y, x, h, w, f"STATS  {'RUNNING' if ar.running else 'paused'}  {speed}  seed {ar.seed}")
  if not ar.a: return
  st = ar.stats()                            # the numbers come from the model
  n, wins, pct = st["games"], st["wins"], st["pct"]
  lead = st["leader"]
  ca, cb = (1, 2) if lead is None else (WIN, LOSE) if lead == ar.a.name else (LOSE, WIN)
  if n:                                      # say who is ahead, plainly
    put(scr, y + 1, x + 2, "LEADER  " + leader_line(st),
        curses.A_BOLD | (0 if lead is None else curses.color_pair(WIN)), width=w - 4)
  y += 1
  bw = max(5, w - 36)
  for j, (name, k, col) in enumerate([(ar.a.name, "a", ca), (ar.b.name, "b", cb),
                                      ("draws", "draws", 0)]):
    put(scr, y + 1 + j, x + 2, f"{name[:14]:14} {wins[k]:6} {pct[k]:5.1f}%  ", curses.color_pair(col))
    put(scr, y + 1 + j, x + 32, bar(wins[k], n, bw), curses.color_pair(col))
  yy = y + 5
  put(scr, yy, x + 2, "recent  ")
  for j, r in enumerate(ar.results[-(w - 13):]):
    put(scr, yy, x + 10 + j, {"a": "A", "b": "B", "d": "·"}[r],
        curses.color_pair({"a": 1, "b": 2, "d": 0}[r]))
  lead = ar.lead[-(w - 13):]
  lo, hi = min(lead), max(lead)
  put(scr, yy + 1, x + 2, "A lead  ")
  put(scr, yy + 1, x + 10, spark(lead), curses.color_pair(1))
  put(scr, yy + 2, x + 10, f"now {ar.lead[-1]:+d}  (range {lo:+d} .. {hi:+d})",
      curses.A_DIM, width=w - 12)
  for j, (k, col) in enumerate([("a", 1), ("b", 2)]):
    name = st[k]
    mix = "  ".join(f"{v} {st['mix'][k][v]:3.0f}%" for v in MOVES) if n else ""
    put(scr, yy + 4 + j, x + 2, f"{name[:14]:14} {mix}  (moves thrown)",
        curses.color_pair(col), width=w - 4)
    put(scr, yy + 6 + j, x + 2, f"{name}: {st['notes'][k]}",
        curses.color_pair(3) if st["broken"][k] else curses.A_DIM, width=w - 4)

def draw(scr, ar):
  "Left hand | game over stats | right hand; menu bar along the bottom."
  scr.erase()
  h, w = scr.getmaxyx()
  sw = max(15, min(22, 6 + max((len(b.name) for b in ar.bots.values()), default=0)))
  if h < 24 or w < 2 * sw + 46:
    put(scr, 0, 0, f"need at least {2 * sw + 46}x24 (have {w}x{h})")
    return scr.refresh()
  menu(scr, h, w)
  ph, mw = h - 1, w - 2 * sw                 # panels sit above the menu bar
  th = max(6, min(ph - 15, 20))              # stats keep 15 rows; game gets the rest
  side(scr, ar, 0, 0, ph, sw, "a")
  top(scr, ar, 0, sw, th, mw)
  bottom(scr, ar, th, sw, ph - th, mw)
  side(scr, ar, 0, w - sw, ph, sw, "b")
  scr.refresh()

def ask(scr, prompt):
  "Read one line in the menu bar."
  h, w = scr.getmaxyx()
  put(scr, h - 1, 0, f" {prompt} ".ljust(w), curses.A_REVERSE | curses.A_BOLD)
  curses.echo(); curses.curs_set(1); scr.timeout(-1)
  try: return scr.getstr(h - 1, len(prompt) + 2, 20).decode().strip()
  except curses.error: return ""
  finally: curses.noecho(); curses.curs_set(0); scr.timeout(20)

# -- main -----------------------------------------------------------------
def start(seed=1, a=None, b=None):
  "Run the TUI (rps.py -tui calls this)."
  locale.setlocale(locale.LC_ALL, "")
  try: curses.wrapper(main, seed, a, b)
  except KeyboardInterrupt: pass

def main(scr, seed, a=None, b=None):
  curses.curs_set(0); curses.use_default_colors(); scr.timeout(20)
  for j, col in enumerate([curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_RED,
                           curses.COLOR_GREEN], 1):    # a, b, lose/error, win
    curses.init_pair(j, col, -1)
  ar, due = Ui(seed), 0
  if a and b: ar.pick(a, b)
  while True:
    if time.time() - ar.scanned > 1: ar.rescan()
    if ar.running and time.time() >= due:
      for _ in range(200 if SPEEDS[ar.speed] == 0 else 1): ar.step()
      due = time.time() + SPEEDS[ar.speed]
    draw(scr, ar)
    k, bots = scr.getch(), list(ar.bots.values())
    if k == ord("q"): return
    elif k in (curses.KEY_LEFT, ord("h")): ar.focus = "a"
    elif k in (curses.KEY_RIGHT, ord("l")): ar.focus = "b"
    elif k == 9: ar.focus = "b" if ar.focus == "a" else "a"        # tab
    elif k in (curses.KEY_UP, ord("k"), curses.KEY_DOWN, ord("j")) and bots:
      mine = getattr(ar, ar.focus)
      j = bots.index(mine) if mine in bots else 0
      j = (j + (-1 if k in (curses.KEY_UP, ord("k")) else 1)) % len(bots)
      setattr(ar, ar.focus, bots[j]); ar.reset()
    elif k == ord(" "): ar.running = not ar.running
    elif k == ord("n"): ar.running = False; ar.step()
    elif k in (ord("+"), ord("=")): ar.speed = min(len(SPEEDS) - 1, ar.speed + 1)
    elif k in (ord("-"), ord("_")): ar.speed = max(0, ar.speed - 1)
    elif k == ord("r"): ar.reset()
    elif k == ord("s"):
      ar.running = False
      if (v := ask(scr, "seed:")).lstrip("-").isdigit(): ar.seed = int(v); ar.reset()
    elif k == ord("S"): ar.seed = random.randrange(10**6); ar.reset()
    elif k == ord("e") and bots:             # hand the screen to the editor
      curses.def_prog_mode(); curses.endwin()
      ed = os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi"
      subprocess.call(shlex.split(ed) + [getattr(ar, ar.focus).path])
      curses.reset_prog_mode(); scr.clear()

if __name__ == "__main__":
  import sys, rps                       # same settings as rps.py
  sys.argv.append("-tui"); rps.cli(rps.the, vars(rps))
