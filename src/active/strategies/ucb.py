"UCB, upper confidence bound: the chance of best, plus 2 x its doubt."
def score(b, r, q):
  p = b / (b + r + 1e-300)
  return p + 2 * (p * (1 - p)) ** .5
