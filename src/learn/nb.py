#!/usr/bin/env python3 -B
# nb.py : naive bayes, its scorecard, and why it decided. Rung 1 of eg2 in
# ../rps/theory.md (classification -> missing knowledge -> anomalies ->
# repair -> planning -> explanation).
#   python3 nb.py -h                         every command and setting
#   python3 nb.py -file ~/gits/moot/classify/diabetes.csv -acc -card
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "!" is the class; "+" or "-" a goal; "X" skips the column.
import math, os, random
from bisect import bisect_right
from collections import Counter
from itertools import combinations
from types import SimpleNamespace as o
from cli import cli, coerce

# -- the : settings (-key value changes one) ------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
the = o(file=os.path.join(HERE, "../../etc/data/signals.csv"),
        seed=1, bins=7, m=2, test=.5,
        top=8, beam=10, k=3, gap=.15)

# -- Num, Sym : columns summarize values (from enuf.py) -------------------
Sym = dict                               # a symbol column: {value: count}
Num = lambda: (0, 0, 0)                  # a number column: (n, mean, m2)

def Col(s): return (Num if s[0].isupper() else Sym)()

def welford(num, v):
  n, mu, m2 = num
  n += 1; d = v - mu; mu += d / n
  return n, mu, m2 + d * (v - mu)

def add(i, v):
  if v == "?": return i
  match i:
    case dict()      : i[v] = i.get(v, 0) + 1
    case (n, mu, m2) : return welford(i, v)
    case o(rows=_)   : # needed for Tbl, defined below
      i.rows += [v]
      i.cols.all = [add(c, x) for c, x in zip(i.cols.all, v)]
  return i

# -- Tbl : tables store rows, summarized into cols ------------------------
def Tbl(src):
  src = iter(src); names = next(src)
  i = o(rows=[], cols=o(names=names, all=[], x=[], y={}, klass=None))
  for at, s in enumerate(names):
    i.cols.all += [Col(s)]
    if s[-1] not in "+-!X": i.cols.x += [at]
    if s[-1] in "+-": i.cols.y[at] = s[-1] != "-"
    if s[-1] == "!": i.cols.klass = at
  for row in src: add(i, row)
  return i

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if line := line.strip(): yield [coerce(x) for x in line.split(",")]

def clone(tbl): return Tbl([tbl.cols.names])

# -- bins : ranges of each column -----------------------------------------
def borders(col, xs, n):
  "Up to n bin edges for a number column; none for symbols."
  xs = [] if type(col) is Sym else sorted(x for x in xs if x != "?")
  return list(dict.fromkeys(xs[j * len(xs) // n] for j in range(n) if xs))

def bin(bs, x):
  "The border that starts x's bin (symbols are their own bin)."
  return x if (x == "?" or not bs) else bs[max(0, bisect_right(bs, x) - 1)]

def discretize(t):
  "A copy of t, each x cell swapped for its bin: so every x is a Sym."
  bins = {at: borders(t.cols.all[at], [r[at] for r in t.rows], the.bins)
          for at in t.cols.x}
  names = [s[0].lower() + s[1:] if at in bins else s
           for at, s in enumerate(t.cols.names)]
  d = Tbl([names] + [[bin(bins.get(at), v) for at, v in enumerate(r)]
                     for r in t.rows])
  d.raw, d.bins = t, bins
  return d

def cond(name, lo, bs):
  "A range as text: a bin runs from its border up to (not incl.) the next."
  if not bs: return f"{name}={lo}"
  hi = bs[bs.index(lo) + 1] if lo != bs[-1] else None
  if hi is None: return f"{name}>={lo:.4g}"
  if lo == bs[0]: return f"{name}<{hi:.4g}"
  return f"{lo:.4g}<={name}<{hi:.4g}"

# -- cells : what a row knows ---------------------------------------------
def _partial(tbl, d):
  "A full row from {name: value}; every other cell is '?'."
  row = ["?"] * len(tbl.cols.names)
  for name, v in d.items(): row[tbl.cols.names.index(name)] = v
  return row

def cells(tbl, row, ats=None):
  "(at, col, v) for every known value; row is a list, or a dict of names."
  row = row if type(row) is list else _partial(tbl, row)
  for at in tbl.cols.x if ats is None else ats:
    if (v := row[at]) != "?": yield at, tbl.cols.all[at], v

# -- nb : naive bayes, one table per class --------------------------------
def like(sym, v, prior):
  "One cell: how likely is v in this column? (an m-estimate)"
  return (sym.get(v, 0) + the.m * prior) / (sum(sym.values()) + the.m)

def likes(t, row, n, nh):
  "One class: log prior + the log like of every known cell."
  prior = (len(t.rows) + 1) / (n + nh)
  return math.log(prior) + sum(math.log(like(c, v, prior))
                               for _, c, v in cells(t, row))

def nb(tbl, rows):
  "One table per class."
  out = {}
  for r in rows: add(out.setdefault(r[tbl.cols.klass], clone(tbl)), r)
  return out

def classify(klasses, row):
  "All classes: the one that likes this row best."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  return max(klasses, key=lambda kl: likes(klasses[kl], row, n, nh))

def others(klasses, kl): return [t for k, t in klasses.items() if k != kl]

# -- why : which cells voted for the winner -------------------------------
def why(klasses, row, a=None, b=None):
  "Each known cell's vote: + for class a, - for b (default: the top two)."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  score = lambda kl: likes(klasses[kl], row, n, nh)
  top = sorted(klasses, key=score, reverse=True)
  a = next(k for k in top if k != b) if a is None else a
  b = next(k for k in top if k != a) if b is None else b
  ta, tb = klasses[a], klasses[b]
  pa, pb = [(len(t.rows) + 1) / (n + nh) for t in (ta, tb)]
  w = lambda t, at, v, p: like(t.cols.all[at], v, p)
  votes = sorted(((math.log(w(ta, at, v, pa) / w(tb, at, v, pb)), at, v)
                  for at, _, v in cells(ta, row)), reverse=True)
  return a, b, votes

# -- card : naive bayes as a scorecard of points to add up ----------------
# All of, and only, Mozina et al. 2004 (nomograms): each range of each
# column gets points (a log odds ratio). The log odds of a class = its
# base + the points of the row's cells. One column at a time: no
# column choice, no combinations of ranges (those come after).
def points(t, rest, at, lo):
  "Log odds ratio: how much this range favours t's class over the rest."
  nb, nr = len(t.rows), sum(len(u.rows) for u in rest)
  prior = nb / (nb + nr)
  b = like(t.cols.all[at], lo, prior)
  r = (sum(u.cols.all[at].get(lo, 0) for u in rest)
       + the.m * (1 - prior)) / (nr + the.m)
  return math.log(b / (r + 1e-32))

def card(klasses, ats):
  "The scorecard for columns ats: per class, a base + each range's points."
  n = sum(len(t.rows) for t in klasses.values())
  out = o(klasses=klasses, ats=ats, base={}, pts={})
  for kl, t in klasses.items():
    rest = others(klasses, kl)
    out.base[kl] = math.log((len(t.rows) + 1) / (n - len(t.rows) + 1))
    out.pts[kl] = {(at, lo): points(t, rest, at, lo) for at in ats
                   for u in klasses.values() for lo in u.cols.all[at]}
  return out

def scores(card, row):
  "Each class's log odds: its base + the points of the row's cells."
  return {kl: card.base[kl] + sum(card.pts[kl].get((at, row[at]), 0)
                                  for at in card.ats)
          for kl in card.klasses}

def carded(card, row):
  "The class the scorecard scores highest."
  s = scores(card, row); return max(s, key=s.get)

def tint(p, top, w):
  "A weight as text: red against, green for; bold if strong, dim if weak."
  s = f"{round(10 * p):+{w}d}"
  if not os.isatty(1): return s             # no colour in files, pipes
  look = 1 if abs(p) > top / 2 else 2 if abs(p) < top / 10 else 22
  return f"\033[{look};{31 if p < 0 else 32}m{s}\033[0m"

def show(tbl, card, bins, w=8):
  "Per class, two lines per column: its ranges, then their points."
  kls = card.klasses; size = lambda kl: len(kls[kl].rows)
  if len(kls) == 2: kls = [min(kls, key=size)]  # 2 classes: the rarer
  nw = max(len(tbl.cols.names[at]) for at in card.ats) + 1
  for kl in kls:                     # points = 10 * log odds ratio, whole
    pts = lambda at, lo: card.pts[kl].get((at, lo), 0)
    top = max(map(abs, card.pts[kl].values())) or 1
    print(f"\n{kl}: base {round(10 * card.base[kl]):+d}")
    for at in card.ats:              # numbers in bin order; else by points
      los = bins[at] or sorted(tbl.cols.all[at],
                               key=lambda lo: pts(at, lo))
      fmt = ".4g" if bins[at] else ""
      print(f"{tbl.cols.names[at]:{nw}}" +
            "".join(f"{lo:>{w}{fmt}}" for lo in los))
      print(" " * nw + "".join(tint(pts(at, lo), top, w) for lo in los))
  sums = range(-40, 41, 10)          # the paper's bottom axis, as a table
  print("\nbase + one per column    =", *[f"{z:+4d}" for z in sums])
  print("            so P(class) is =",
        *[f"{1 / (1 + math.exp(-z / 10)):4.2f}" for z in sums])

# -- top : (our extension) which columns go on the card -------------------
# Not in the paper. Rank a column by its best range: cover * gain^2.
def power(t, rest, at, lo):
  "cover * gain^2: gain = precision's rise over the base rate (0..1)."
  nb, nr = len(t.rows), sum(len(u.rows) for u in rest)
  b = t.cols.all[at].get(lo, 0)
  r = sum(u.cols.all[at].get(lo, 0) for u in rest)
  base = nb / (nb + nr)
  if not b or base == 1: return 0
  gain = max(0, (b / (b + r) - base) / (1 - base))
  return b / nb * gain ** 2

def tops(tbl, klasses):
  "The `top` columns whose best range (for any class) has most power."
  s = {}
  for kl, t in klasses.items():
    for at in tbl.cols.x:
      for lo in t.cols.all[at]:
        s[at] = max(s.get(at, 0), power(t, others(klasses, kl), at, lo))
  return sorted(tbl.cols.x, key=lambda at: -s.get(at, 0))[:the.top]

# -- audit : (our extension) check conjunctions of ranges -----------------
# Not in the paper. Points assume columns are independent, so compare
# the card's sum with the counted rows for pairs and triples of ranges.
def audit(tbl, card, rows):
  "Where adding points misleads: the card says one P, the rows another."
  out, y, enough = [], tbl.cols.klass, len(rows) ** .5
  for kl, t in card.klasses.items():
    rest = others(card.klasses, kl)
    good = sorted(((at, lo) for at in card.ats for lo in t.cols.all[at]),
                  key=lambda x: -power(t, rest, *x))[:the.beam]
    for n in range(2, the.k + 1):
      for rs in combinations(good, n):
        if len({at for at, _ in rs}) < n: continue      # one per column
        hit = [r[y] == kl for r in rows
               if all(r[at] == lo for at, lo in rs)]
        if len(hit) < enough: continue
        z = card.base[kl] + sum(card.pts[kl][x] for x in rs)
        says, data = 1 / (1 + math.exp(-z)), sum(hit) / len(hit)
        if abs(says - data) >= the.gap:
          out += [o(kl=kl, ranges=rs, says=says, data=data, n=len(hit))]
  return sorted(out, key=lambda c: -abs(c.says - c.data))

# -- eval : train:test splits, cross-validation ---------------------------
def trainTest(rows, test=None):
  "Shuffled rows, split: the last `test` fraction is for testing."
  rows = rows[:]; random.shuffle(rows)
  cut = int(len(rows) * (1 - (the.test if test is None else test)))
  return rows[:cut], rows[cut:]

def data():
  "The csv as a binned table (bins over all rows, before any split)."
  random.seed(the.seed); return discretize(Tbl(csv(the.file)))

def load():
  t = data(); return t, *trainTest(t.rows)

def xval(rows, repeats=5, folds=2):
  "5x2 cross-validation: each repeat shuffles, then each half tests."
  for _ in range(repeats):
    rows = rows[:]; random.shuffle(rows); n = len(rows) // folds
    for j in range(folds):
      yield rows[:j * n] + rows[(j + 1) * n:], rows[j * n:(j + 1) * n]

# -- eg : commands: -x runs eg_x (see cli.py) -----------------------------
def eg_acc():
  "train on some rows, test on the rest: accuracy vs the majority class"
  t, train, test = load(); kl = nb(t, train)
  acc = sum(classify(kl, r) == r[t.cols.klass] for r in test) / len(test)
  most = Counter(r[t.cols.klass] for r in train).most_common(1)[0][0]
  base = sum(r[t.cols.klass] == most for r in test) / len(test)
  print(f"{os.path.basename(the.file)}: nb {100 * acc:.0f}%"
        f"  majority {100 * base:.0f}%"
        f"  ({len(train)} train, {len(test)} test)")

def eg_xval():
  "5x2 cross-validation: accuracy of nb, its scorecard, the majority class"
  t = data(); y = t.cols.klass
  accs, cards, bases = [], [], []
  pct = lambda f, rows: 100 * sum(f(r) == r[y] for r in rows) / len(rows)
  for train, test in xval(t.rows):
    kl = nb(t, train); c = card(kl, tops(t, kl))
    most = Counter(r[y] for r in train).most_common(1)[0][0]
    accs += [pct(lambda r: classify(kl, r), test)]
    cards += [pct(lambda r: carded(c, r), test)]
    bases += [pct(lambda r: most, test)]
  sd = lambda xs: (sum((x - sum(xs) / len(xs)) ** 2 for x in xs)
                   / (len(xs) - 1)) ** .5
  print(f"{os.path.basename(the.file):30} nb {sum(accs) / 10:5.1f} "
        f"({sd(accs):4.1f})  card {sum(cards) / 10:5.1f} "
        f"({sd(cards):4.1f})  majority {sum(bases) / 10:5.1f}")

def eg_card():
  "the scorecard, then caveats: where its sums and the rows disagree"
  t = data(); kl = nb(t, t.rows)
  c = card(kl, tops(t, kl)); show(t.raw, c, t.bins)
  say = lambda at, lo: cond(t.raw.cols.names[at], lo, t.bins[at])
  bad = audit(t, c, t.rows)
  print(f"\ncaveats: {len(bad)} (card v rows differ by >= {the.gap})")
  for x in bad[:10]:
    print(f"  {x.kl}: says {x.says:.2f}, rows {x.data:.2f} (n={x.n})  " +
          " and ".join(say(at, lo) for at, lo in x.ranges))

def eg_why():
  "why nb called the first test row what it did"
  t, train, test = load(); kl = nb(t, train); r = test[0]
  say = lambda at, v: cond(t.raw.cols.names[at], v, t.bins[at])
  a, b, votes = why(kl, r)
  print(f"{a} over {b} (really {r[t.cols.klass]}):")
  for w, at, v in votes: print(f"  {w:+6.2f}  {say(at, v)}")
  for c in kl:                       # then, briefly, every other class
    if c in (a, b): continue
    votes = why(kl, r, a, c)[2]
    print(f"{a} over {c}: {sum(w for w, _, _ in votes):+.1f}",
          *[f"{say(at, v)} {w:+.1f}" for w, at, v in votes[:3]], sep=", ")

def eg_partial():
  "classify from only the first two x columns of the first test row"
  t, train, test = load(); kl = nb(t, train)
  d = {t.cols.names[at]: test[0][at] for at in t.cols.x[:2]}
  print(d, "=>", classify(kl, d))

if __name__ == "__main__": cli(the, globals())
