"PI, probability of improvement: the chance this row is one of the best."
def score(b, r, q): return b / (b + r + 1e-300)
