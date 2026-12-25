"Explore first, exploit last: q falls from 1 to 0 as labels are spent."
def score(b, r, q): return (b + r * q) / abs(b * q - r + 1e-300)
