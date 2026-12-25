#!/usr/bin/env python3 -B
# qrytui.py : a browser for qry.py. Left: the demos (the files in -demos)
# and the tables (the csv files in -dir). Top right: the chosen demo's
# query. Bottom right: the rows it returns, or its error. All the
# querying is qry.py's; this file only draws and reads keys.
#  pick  up/down (k/j) a demo; it runs at once
#  edit  enter opens the query in -editor (nano); save, exit: it reruns
#        edits go to a scratch copy (marked *);   r throws that away
#  see   s the tables' columns     [ ] (pgup/pgdn) scroll     q quit
# usage: python3 qry.py --tui   (or qrytui.py; -dir D picks the csv files)
import curses, locale, os, re, shlex, shutil, subprocess, tempfile
import textwrap
from types import SimpleNamespace as o

Q    = None                          # the qry.py module: set by start()
MENU  = " ↑↓ demo   enter edit   r reset   s columns   [ ] scroll   q quit"
RED, GREEN, CYAN, YELLOW, BLUE, MAGENTA = 1, 2, 3, 4, 5, 6
INKS  = dict(com=BLUE, str=RED, verb=CYAN, op=MAGENTA, col=YELLOW,
             num=GREEN)              # the same colours as qry.nanorc
PAINT = None                         # what to colour: set by start()

# -- model : the tables, the demos, and the one now showing ---------------
def Ui(q):
  return fresh(o(T=q.tables(q.the.dir), tmp=tempfile.mkdtemp(), at=0))

def path(ui, scratch=False):
  "The chosen demo's file: its scratch copy, if asked for or if it exists."
  s = os.path.join(ui.tmp, ui.files[ui.at])
  if scratch or os.path.exists(s): return s
  return os.path.join(Q.the.demos, ui.files[ui.at])

def fresh(ui):
  "(Re)list the demos; read the chosen one; run it: rows, or an error."
  ui.files = sorted(f for f in os.listdir(Q.the.demos)
                    if f.endswith(".qry"))
  ui.at %= len(ui.files)
  ui.top, ui.cols, ui.rows, ui.err = 0, False, [], ""
  ui.text = open(path(ui)).read()
  try: ui.rows = Q.run(ui.text, ui.T)
  except Exception as e: ui.err = f"{type(e).__name__}: {e}"
  return ui

def edit(scr, ui):
  "Step aside; edit a scratch copy in the editor; come back and rerun."
  if not os.path.exists(path(ui, True)):
    shutil.copy(path(ui), path(ui, True))
  curses.endwin()
  subprocess.call(shlex.split(Q.the.editor) + [path(ui)])
  scr.refresh(); fresh(ui)

def press(scr, ui, k):
  "Act on key k; false means quit."
  if   k == ord("q"): return False
  elif k in (ord("j"), curses.KEY_DOWN): ui.at += 1; fresh(ui)
  elif k in (ord("k"), curses.KEY_UP):   ui.at -= 1; fresh(ui)
  elif k in (10, 13, curses.KEY_ENTER):  edit(scr, ui)
  elif k == ord("r"):
    if os.path.exists(path(ui, True)): os.remove(path(ui, True))
    fresh(ui)
  elif k == ord("s"): ui.cols = not ui.cols; ui.top = 0
  elif k in (ord("]"), curses.KEY_NPAGE): ui.top += 10
  elif k in (ord("["), curses.KEY_PPAGE): ui.top = max(0, ui.top - 10)
  return True

# -- views : what the bottom right pane can show, as (text, ink) ----------
def cell(v, w=28):
  s = f"{v:.2f}" if type(v) is float else str(v)
  return s if len(s) <= w else s[:w - 1] + "…"

def rows(ui, width):
  "The query's rows as a table: a header, then one aligned line each."
  if ui.err: return [(s, RED) for s in textwrap.wrap(ui.err, width)]
  rs = [r if type(r) is dict else dict(value=r) for r in ui.rows]
  if not rs: return [("(no rows)", YELLOW)]
  short = [k.split(".")[-1] for k in rs[0]]     # "prod.price" -> "price"
  hs = {k: s if short.count(s) == 1 else k for k, s in zip(rs[0], short)}
  ws = {k: max(len(hs[k]), *[len(cell(r[k])) for r in rs]) for k in hs}
  def line(r):
    return "  ".join(cell(r[k]).rjust(w) if type(r[k]) in (int, float)
                     else cell(r[k]).ljust(w) for k, w in ws.items())
  return [(line(hs), CYAN)] + [(line(r), 0) for r in rs]

def columns(ui, width):
  "Every table, and the names of its columns."
  out = []
  for k, t in vars(ui.T).items():
    out += [(f"T.{k}  ({len(t)} rows)", CYAN)]
    out += [(s, 0) for s in textwrap.wrap(
              "  ".join(n.split(".")[1] for n in t._names), width,
              initial_indent="  ", subsequent_indent="  ")] + [("", 0)]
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

def words(q):
  "One pattern that finds every kind of word that paint() colours."
  return re.compile(
    r"(?P<com>#.*)|(?P<str>\"[^\"]*\"|'[^']*')"
    rf"|(?P<verb>\b(?:{'|'.join(q.VERBS)})=)"
    rf"|(?P<op>\b(?:{'|'.join([*q.OPS, *q.AGGS])})\b)"
    r"|(?P<col>\b[cT](?:\.\w+)+)|(?P<num>\b\d+(?:\.\d+)?\b)")

def paint(scr, y, x, s, width):
  "Put one line of a query, each kind of word in its own colour."
  at = 0
  for m in [*PAINT.finditer(s), None]:
    end = m.start() if m else len(s)
    if width > at: put(scr, y, x + at, s[at:end], 0, width - at)
    if m and width > end:
      put(scr, y, x + end, m.group(), ink(INKS[m.lastgroup]), width - end)
    at = m.end() if m else at

def left(scr, ui, h, lw):
  "Top: the demos, the chosen one lit. Bottom: the tables and their sizes."
  th = min(len(vars(ui.T)) + 2, h // 2); dh = h - th
  box(scr, 0, 0, dh, lw, "demos")
  skip = max(0, ui.at - (dh - 3))                # keep the chosen in view
  for j, f in enumerate(ui.files[skip:skip + dh - 2]):
    star = "*" if os.path.exists(os.path.join(ui.tmp, f)) else " "
    put(scr, 1 + j, 1, f"{star}{f[:-4]}".ljust(lw - 2),
        curses.A_REVERSE if j + skip == ui.at else 0, lw - 2)
  box(scr, dh, 0, th, lw, "tables")
  for j, (k, rs) in enumerate(list(vars(ui.T).items())[:th - 2]):
    put(scr, dh + 1 + j, 2, f"T.{k}".ljust(lw - 9) + f"{len(rs):5}",
        0, lw - 3)

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx()
  if h < 16 or w < 70:
    put(scr, 0, 0, f"need at least 70x16 (have {w}x{h})")
    return scr.refresh()
  h -= 1; lw = 12 + max(map(len, [*vars(ui.T), *ui.files]))
  left(scr, ui, h, lw)
  text = ui.text.rstrip().split("\n")
  qh = max(3, min(h // 2, len(text) + 2))
  box(scr, 0, lw, qh, w - lw, "query")
  for j, s in enumerate(text[:qh - 2]):
    paint(scr, 1 + j, lw + 2, s, w - lw - 3)
  lines = (columns if ui.cols else rows)(ui, w - lw - 4)
  ui.top = max(0, min(ui.top, len(lines) - 1))
  title = ("columns" if ui.cols else "error" if ui.err else
           f"{len(ui.rows)} rows")
  box(scr, qh, lw, h - qh, w - lw, title)
  for j, (s, c) in enumerate(lines[ui.top:ui.top + h - qh - 2]):
    put(scr, qh + 1 + j, lw + 2, s, ink(c, c == CYAN), w - lw - 3)
  put(scr, h, 0, MENU.ljust(w), curses.A_REVERSE)
  scr.refresh()

# -- main -----------------------------------------------------------------
def start(q):
  "Run the screen on module q (qry.py --tui calls this)."
  global Q, PAINT; Q, PAINT = q, words(q)
  locale.setlocale(locale.LC_ALL, "")
  try: curses.wrapper(main)
  except KeyboardInterrupt: pass

def main(scr):
  curses.curs_set(0); curses.use_default_colors()
  for n, c in ((RED, curses.COLOR_RED), (GREEN, curses.COLOR_GREEN),
               (CYAN, curses.COLOR_CYAN), (YELLOW, curses.COLOR_YELLOW),
               (BLUE, curses.COLOR_BLUE), (MAGENTA, curses.COLOR_MAGENTA)):
    curses.init_pair(n, c, -1)
  ui = Ui(Q)
  try:
    while True:
      draw(scr, ui)
      if not press(scr, ui, scr.getch()): return
  finally: shutil.rmtree(ui.tmp)

if __name__ == "__main__":
  import sys, qry                    # same settings as qry.py
  sys.argv.append("--tui"); qry.cli(qry.the, vars(qry))
