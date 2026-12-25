# strategies.py : how active.py picks the next row to label. Each one
# scores an unlabelled row from b and r (how much it looks like the best,
# and the rest, of the labelled rows) and q (the share of the budget not
# yet spent: 1 at the start, 0 at the end). The top score is labelled
# next. To add one: write the function; add it to the list in HOWS.
import random

def adapt(b, r, q):   return (b + r * q) / abs(b * q - r + 1e-300)
def exploit(b, r, q): return b / (r + 1e-300)            # adapt, q = 0
def explore(b, r, q): return (b + r) / abs(b - r + 1e-300)      # q = 1
def b2(b, r, q):      return b * b / (b + r + 1e-300)
def best(b, r, q):    return b
def rest(b, r, q):    return r                           # a control
def rminusb(b, r, q): return r - b                       # a control
def rand(b, r, q):    return random.random()             # a control
def tpe(b, r, q):     return b / (r + 1e-300)            # = exploit
def pi(b, r, q):      return b / (b + r + 1e-300)
def ucb(b, r, q):     p = pi(b, r, q); return p + 2 * (p * (1 - p)) ** .5
def ts(b, r, q):
  p = pi(b, r, q); return random.betavariate(1 + 10 * p, 11 - 10 * p)

HOWS = {f.__name__: f for f in [adapt, exploit, explore, b2, best, rest,
                                rminusb, rand, tpe, pi, ucb, ts]}
