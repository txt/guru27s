"Doubt the model: where best and rest nearly tie. (adapt, with q = 1.)"
def score(b, r, q): return (b + r) / abs(b - r + 1e-300)
