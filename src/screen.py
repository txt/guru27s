# screen.py : the screens. First, what any screen here needs: text that
# clips, colours, a titled frame, and the loop that draws, reads a key,
# and acts on it.
#   put(scr, y, x, s)             text at y, x; clipped at the edges
#   ink(RED)                      a colour, to pass to put
#   box(scr, y, x, h, w, title)   a frame; lines (text, colour) inside it
#   bars(vs, height, top)         numbers as bars: rows of text, top first
#   small(scr, h, w)              true, and says so, if the screen is
#   run(new, draw, press)         ui = new(); then draw(scr, ui), read a
#                                 key k, press(scr, ui, k); false = quit
#                                 tick(ui), if given, runs between keys
# Then the screen that every duel shares (see duel.py):
#   start(the, make, view)        run it, on the task that make() makes
# Right: method A, over method B. Left: the lesson's own choices; under
# them (the bottom third), its settings ("Config").
# Middle, top: the run now, for the side in focus, as the lesson's view
# draws it: view(ui, i, h, w) returns a few words for the pane's title,
# and the pane's lines, for side i in h rows of w columns. Watch a few
# steps; then speed up. Middle, below: for each side, this round's runs
# (one cost per seed) and, once -repeats runs are in, their mean (the
# runs go, the mean stays, the run stops, with the last run's end still
# on show); then the verdict. "-repeats 1" stops after every run. All the
# logic is duel.py's and the lesson's; this file only draws and reads
# keys.
#  pick   tab: A, B, the rest   up/down (k/j) picks one: the duel restarts
#         left/right (h/l): the last, next folder (names like a/b are
#         shown as folders; only the one in use is open)
#  set    tab on to the settings; up/down picks one; enter, type, enter
#  run    space starts, pauses a round   + - 4 times faster, slower
#         g to the round's end, at once
#  redo   r reset: the same duel again    s S next, last seed    q quit
import curses, locale, textwrap
from types import SimpleNamespace as o
from lib import coerce, mean
from duel import Duel, more, verdict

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

def bars(vs, height, top, wide=1):
  "Numbers (0..top) as bars, `height` rows tall, each `wide` columns."
  def bar(v, row):
    full = round(8 * height * v / top)           # v's bar, in eighths
    return " ▁▂▃▄▅▆▇█"[max(0, min(8, full - 8 * row))]
  return ["".join(bar(v, row) * wide for v in vs)
          for row in range(height - 1, -1, -1)]

def small(scr, h, w):
  "True, and says so, if the screen is smaller than w x h."
  H, W = scr.getmaxyx()
  if H < h or W < w:
    put(scr, 0, 0, f"need at least {w}x{h} (have {W}x{H})"); scr.refresh()
    return True

def run(new, draw, press, tick=None, ms=30):
  "The whole screen: colours on, then draw, read a key, press; to quit."
  def main(scr):
    curses.curs_set(0); curses.use_default_colors()
    for n, hue in enumerate(HUES, 1):
      curses.init_pair(n, getattr(curses, "COLOR_" + hue), -1)
    ui = new(); dirty = True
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

# -- duel : the state of the screen that every duel shares ----------------
MENU = (" tab focus  ↑↓←→ pick  enter set  space run  g go  +- speed"
        "  r reset  q quit")

def Ui(the, make, view):
  ui = fresh(o(the=the, make=make, view=view, at=0, auto=False, v="",
               hz=0, task=None, d=None, opt=0, msg=""))
  ui.hz = ui.task.hz                 # at the start: steps a second
  return ui

def fresh(ui):
  "Make the task the settings ask for; start its duel, from -seed."
  t = ui.the; task = ui.make()
  d = Duel(task, [t.how, t.vs], t.seed)          # if we get here, all ok
  ui.task, ui.d, ui.auto, ui.v = task, d, False, ""
  ui.keys = list(task.picks)         # the lists tab visits: A, B, ...
  def text(k): return type(getattr(t, k)) is str         # numbers first
  ui.opts = sorted([k for k in vars(t) if k not in ui.keys], key=text)
  return ui

def reset(ui, key, new):
  "Set a setting; the duel restarts. If that fails: undo it, and say so."
  old = getattr(ui.the, key)
  try: setattr(ui.the, key, new); fresh(ui)
  except Exception as e:
    setattr(ui.the, key, old)        # the old duel is still there
    ui.msg = f" -{key} {new}: {type(e).__name__} {e}"

def step(lst, x, n):
  "The item n after x in lst, wrapping; the first, if x is not there."
  return lst[(lst.index(x) + n) % len(lst)] if x in lst else lst[0]

def folder(name): return name.rpartition("/")[0]

def pick(ui, n, hop=False):
  "Step n on in the list in focus (or n folders on); the duel restarts."
  if ui.at == len(ui.keys):          # the settings: just move
    ui.opt = (ui.opt + n) % len(ui.opts); return
  key = ui.keys[ui.at]
  lst, now = ui.task.picks[key], getattr(ui.the, key)
  if hop:
    there = step(list(dict.fromkeys(map(folder, lst))), folder(now), n)
    lst, now = [x for x in lst if folder(x) == there], None
  reset(ui, key, step(lst, now, n) if now else lst[0])

def change(ui, key, s):
  "Set a setting from typed text, if it is the same kind as the old one."
  new = coerce(s)
  if (type(new) is str) == (type(getattr(ui.the, key)) is str):
    reset(ui, key, new)
  else: ui.msg = f" -{key} {s}: wrong kind of value"

def ask(scr, prompt):
  "Read a line, on the screen's last row. Enter ends it; esc drops it."
  h, w = scr.getmaxyx(); s = ""
  while True:
    put(scr, h - 1, 0, (prompt + s + "_").ljust(w), curses.A_REVERSE)
    scr.refresh(); k = scr.getch()
    if k in (10, 13, curses.KEY_ENTER): return s
    if k == 27: return ""
    if k in (8, 127, curses.KEY_BACKSPACE): s = s[:-1]
    elif 32 <= k < 127: s += chr(k)

def tick(ui):
  "Between keys: if running, some steps for each side. True = redraw."
  if ui.auto:
    for _ in range(max(1, ui.hz // 50)):         # 50 redraws a second
      d = ui.d; n = len(d.costs[0]); more(d)
      if n < len(d.costs[0]) and len(d.costs[0]) % ui.the.repeats == 0:
        ui.v, ui.auto = verdict(ui.task, d.costs), False
        break                                    # round over: stop
    return True

def press(scr, ui, k):
  "One key: change the state. False = quit."
  ch = chr(k) if 0 < k < 256 else "\0"; ui.msg = ""
  if ch == "q": return False
  if k == curses.KEY_DOWN or ch == "j": pick(ui, 1)
  elif k == curses.KEY_UP or ch == "k": pick(ui, -1)
  elif k == curses.KEY_RIGHT or ch == "l": pick(ui, 1, True)
  elif k == curses.KEY_LEFT or ch == "h": pick(ui, -1, True)
  elif ch == "\t": ui.at = (ui.at + 1) % (len(ui.keys) + 1)
  elif ch in "\n\r" and ui.at == len(ui.keys):
    key = ui.opts[ui.opt]
    if s := ask(scr, f" -{key} (now {getattr(ui.the, key)}): "):
      change(ui, key, s)
  elif ch == "r": reset(ui, "seed", ui.the.seed)
  elif ch in "sS": reset(ui, "seed", ui.the.seed + (ch == "s") * 2 - 1)
  elif ch == " ": ui.auto = not ui.auto
  elif ch == "g":
    ui.auto = True
    while ui.auto: tick(ui)          # no drawing, to the round's end
  elif ch in "+=-":                  # four times faster, or slower
    ui.hz = ui.hz // 4 if ch == "-" else ui.hz * 4
    ui.hz = max(1, min(ui.task.top, ui.hz))
    scr.timeout(max(20, 1000 // ui.hz))
  return True

def nums(what, xs, width, c):
  "A name, then numbers, wrapped to the width: lines of one colour."
  s = what + " ".join(f"{x:.0f}" for x in xs)
  return [(s, c) for s in textwrap.wrap(
            s, width, subsequent_indent=" " * len(what))]

def score(ui, width):
  "Each side: past rounds' means, this round's runs. Verdict; a note."
  n, d, out = ui.the.repeats, ui.d, []
  for i, costs in enumerate(d.costs):
    full = len(costs) // n * n
    means = [mean(costs[j:j + n]) for j in range(0, full, n)]
    out += (nums("AB"[i] + " means ", means, width, CYAN)[:1] +
            nums("  runs  ", costs[full:], width, YELLOW) + [("", 0)])[:3]
  say = ("no round finished yet" if not ui.v else
         "one run each: too few to judge" if n < 2 else
         "A and B are the SAME" if ui.v == "same" else
         f"{ui.v} ({d.hows['AB'.index(ui.v)]}) {ui.task.won}")
  return out + [(say, GREEN if "(" in say else YELLOW),
                (ui.task.note, 0)]

def tree(lst, now):
  "A list as lines, a/b names as folders (only now's is open); now's line."
  counts, out, lit = {}, [], None
  for name in lst: counts[folder(name)] = counts.get(folder(name), 0) + 1
  for name in lst:
    f = folder(name)
    if f and counts[f]:
      out += [(f"{f}/ {counts[f]}", BLUE)]; counts[f] = 0     # just once
    if f in ("", folder(now)):
      if name == now: lit = len(out)
      out += [("  " * bool(f) + name.rpartition("/")[2], 0)]
  return out, lit

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if small(scr, 22, 80): return
  h -= 1; pw = max(12, 4 + max(map(len, ui.task.hows)))  # A and B
  dw = 16 + 8 * (w >= 100)                       # the left
  mw = w - pw - dw                               # the middle
  ah = h // 2; sh = 10                           # A's height, the score's
  t, d, left = ui.the, ui.d, ui.keys[2:]
  oh = h // 3                                    # the settings' height
  lh = (h - oh) // len(left)                     # a left list's height
  panes = [(0, w - pw, ah, pw, "A"), (ah, w - pw, h - ah, pw, "B")] + [
    (j * lh, 0, h - oh - j * lh if key == left[-1] else lh, dw,
     key.title()) for j, key in enumerate(left)]
  for j, (key, (y, x, hh, ww, title)) in enumerate(zip(ui.keys, panes)):
    box(scr, y, x, hh, ww, title + " ↑↓" * (j == ui.at),
        *tree(ui.task.picks[key], getattr(t, key)))
  on = ui.at == len(ui.keys)                     # focus: the settings?
  box(scr, h - oh, 0, oh, dw, "Config" + " ↑↓" * on,
      [(f"{k:7} {getattr(t, k)}", 0) for k in ui.opts],
      ui.opt if on else None)
  i = ui.at if ui.at < 2 else 0                  # the side to watch
  what, lines = ui.view(ui, i, h - sh - 2, mw - 4)
  box(scr, 0, dw, h - sh, mw,
      f"{'AB'[i]}: {d.hows[i]}, seed {d.seed}, {what}", lines)
  seen = len(d.costs[0]) - d.done                # runs before this one
  lo = t.seed + seen // t.repeats * t.repeats
  box(scr, h - sh, dw, sh, mw,
      f"round {(lo - t.seed) // t.repeats + 1}: seeds {lo} to "
      f"{lo + t.repeats - 1}, {'running' if ui.auto else 'paused'}"
      f", {ui.hz} a second", score(ui, mw - 4))
  put(scr, h, 0, (ui.msg or MENU).ljust(w), curses.A_REVERSE)
  scr.refresh()

def start(the, make, view):
  "Run the duel screen (a lesson's tui.py calls this, with its view)."
  ui = Ui(the, make, view)
  def new(): return ui
  run(new, draw, press, tick=tick, ms=1000 // ui.hz)
