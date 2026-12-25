"TS, Thompson sampling: draw a chance of best per row; top draw wins."
import random
def score(b, r, q):
  p = b / (b + r + 1e-300)
  return random.betavariate(1 + 10 * p, 1 + 10 * (1 - p))
