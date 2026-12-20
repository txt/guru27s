#!/usr/bin/env -S python3 -B
"""BSD robots. @ = you, + = robot, * = scrap. Lure robots to crash.

usage: robots.py [bots-per-level=5] [start-level=1]  e.g. ./robots.py 3 4
"""
import curses, sys, random as R

W, H = 60, 20
MAX = W * H // 3                                   # most bots on board
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5   # bots per level
PRE = [1, 2, 3, 5, 10, 20, 50]                     # N key cycles these
V = [(x, y) for y in (-1, 0, 1) for x in (-1, 0, 1)]
K = dict(zip("789456123ykuh.lbjn", V * 2))
K[" "] = (0, 0)                                    # space = stand still
K.update(zip("KEY_UP KEY_DOWN KEY_LEFT KEY_RIGHT".split(),
             [(0, -1), (0, 1), (-1, 0), (1, 0)]))
sgn = lambda n: (n > 0) - (n < 0)
rnd = lambda: (R.randrange(W), R.randrange(H))

# ------------------------------------------------------------ robot ai
# Each takes (player, bot), returns that bot's step for this turn.
chase = lambda p, b: (sgn(p[0] - b[0]), sgn(p[1] - b[1]))
drunk = lambda p, b: R.choice(V) if R.random() < .3 else chase(p, b)
fast = lambda p, b: tuple(sgn(d) * min(2, abs(d))     # leaps over scrap
                          for d in (p[0] - b[0], p[1] - b[1]))
SPEC = [(1, "chase", chase), (4, "drunk", drunk), (7, "fast", fast)]
spec = lambda lvl: [s for s in SPEC if s[0] <= lvl][-1]

# ---------------------------------------------------------------- model
class Game:
    "Rules only. Knows nothing about screens or keys."

    def __init__(self, lvl=1, sc=0):
        self.lvl, self.sc = lvl, sc
        self.spawn()

    def spawn(self):
        "Fresh board for the current level, with its robot species."
        _, self.kind, self.ai = spec(self.lvl)
        self.heaps, self.p, self.bots = set(), rnd(), []
        while len(self.bots) < min(self.lvl * N, MAX):
            b = rnd()
            if b != self.p and b not in self.bots: self.bots.append(b)

    def move(self, d):
        "Shift player by d, unless off board or onto scrap."
        q = (self.p[0] + d[0], self.p[1] + d[1])
        if 0 <= q[0] < W and 0 <= q[1] < H and q not in self.heaps:
            self.p = q

    def port(self): self.p = rnd()

    def tick(self):
        "Robots take their step. False if that killed us."
        n, p, h = len(self.bots), self.p, self.heaps
        nb = [(min(max(b[0] + d[0], 0), W - 1),
               min(max(b[1] + d[1], 0), H - 1))
              for b in self.bots for d in [self.ai(p, b)]]
        self.bots = []
        for b in nb:
            if b in h or nb.count(b) > 1: h.add(b)
            else: self.bots.append(b)
        self.sc += n - len(self.bots)
        return p not in self.bots and p not in h

    @property
    def won(self): return not self.bots

# ----------------------------------------------------------------- view
def view(s, g):
    s.erase()
    s.addstr(0, 0, (f"level {g.lvl} {g.kind}   bots {len(g.bots)}   "
                    f"score {g.sc}   N={N}").ljust(W)[:W])
    s.addstr(H + 1, 0, "move:789/ykuh  t:port  w:wait  N:#bots  q:quit")
    for ch, pts in (("*", g.heaps), ("+", g.bots), ("@", [g.p])):
        for x, y in pts: s.addstr(y + 1, x, ch)
    s.refresh()


def boom(s, g):
    "Death: replay the killing blow, blow up, wait for r or q."
    a = curses.color_pair(1) | curses.A_BOLD | curses.A_REVERSE
    for f in "X*X*#":
        view(s, g)
        for x, y in [(g.p[0] + d[0], g.p[1] + d[1]) for d in V]:
            ch = f if (x, y) == g.p or f == "#" else " "
            if 0 <= x < W and 0 <= y < H: s.addstr(y + 1, x, ch, a)
        s.refresh(); curses.flash(); curses.napms(140)
    s.addstr(0, 0, (f"*** DEAD ***  level {g.lvl}  score {g.sc}"
                    "   r=restart  q=quit").ljust(W), a)
    s.refresh(); curses.flushinp()
    while True:
        k = s.getkey()
        if k in ("r", "q"): return k

# ----------------------------------------------------------- controller
def main(s):
    global N
    if s.getmaxyx() < (H + 2, W): raise SystemExit("need 60x22 term")
    curses.curs_set(0)
    try:
        curses.start_color(); curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_RED, -1)
    except curses.error: pass
    lvl0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    g = Game(lvl0)
    while True:
        view(s, g)
        c = s.getkey()
        if c == "q": return
        if c in ("N", "#"):
            N = PRE[(PRE.index(N) + 1) % len(PRE)] if N in PRE else PRE[0]
            g.spawn(); continue
        if c == "t": g.port()
        elif c in K: g.move(K[c])
        elif c != "w": continue
        alive = g.tick()
        while alive and c == "w" and not g.won: alive = g.tick()
        if not alive:
            if boom(s, g) == "q": return
            g = Game(lvl0)
        elif g.won:
            g.lvl += 1; g.spawn()


curses.wrapper(main)
