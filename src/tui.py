# tui.py : what every screen here needs: text that clips, colours, a
# titled frame, and the loop that draws, reads a key, and acts on it.
#   put(scr, y, x, s)             text at y, x; clipped at the edges
#   ink(RED)                      a colour, to pass to put
#   box(scr, y, x, h, w, title)   a frame; lines (text, colour) inside it
#   small(scr, h, w)              true, and says so, if the screen is
#   run(new, draw, press)         ui = new(); then draw(scr, ui), read a
#                                 key k, press(scr, ui, k); false = quit
#                                 tick(ui), if given, runs between keys
import curses, locale

HUES = "RED GREEN CYAN YELLOW BLUE MAGENTA".split()
RED, GREEN, CYAN, YELLOW, BLUE, MAGENTA = 1, 2, 3, 4, 5, 6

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

def box(scr, y, x, h, w, title, lines=(), lit=None):
  "A titled frame around (text, colour) lines; line `lit` reversed, seen."
  put(scr, y, x, "┌" + "─" * (w - 2) + "┐")
  for j in range(1, h - 1):
    put(scr, y + j, x, "│"); put(scr, y + j, x + w - 1, "│")
  put(scr, y + h - 1, x, "└" + "─" * (w - 2) + "┘")
  put(scr, y, x + 2, f" {title} "[:w - 4], ink(CYAN, True))
  top = max(0, (lit or 0) - (h - 3))             # scroll down to `lit`
  for j, (s, c) in enumerate(lines[top:top + h - 2]):
    put(scr, y + 1 + j, x + 2, s.ljust(w - 4), ink(c, c == CYAN) |
        (curses.A_REVERSE if j + top == lit else 0), w - 4)

def small(scr, h, w):
  "True, and says so, if the screen is smaller than w x h."
  H, W = scr.getmaxyx()
  if H < h or W < w:
    put(scr, 0, 0, f"need at least {w}x{h} (have {W}x{H})"); scr.refresh()
    return True

def run(new, draw, press, wait="", tick=None, ms=30):
  "The whole screen: colours on, then draw, read a key, press; to quit."
  def main(scr):
    curses.curs_set(0); curses.use_default_colors()
    for n, hue in enumerate(HUES, 1):
      curses.init_pair(n, getattr(curses, "COLOR_" + hue), -1)
    put(scr, 0, 0, wait); scr.refresh(); ui = new(); dirty = True
    if tick: scr.timeout(ms)         # no key in ms: getch gives -1
    while True:
      if dirty: draw(scr, ui)
      k = scr.getch()
      if k == -1: dirty = tick and tick(ui)      # true = redraw
      elif press(scr, ui, k): dirty = True
      else: return
  locale.setlocale(locale.LC_ALL, "")
  try: curses.wrapper(main)
  except KeyboardInterrupt: pass
