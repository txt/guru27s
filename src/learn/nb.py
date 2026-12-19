#!/usr/bin/env python3
# nb.py : naive bayes, its rules, and why it decided. Rung 1 of eg2 in
# ../rps/theory.md (classification -> missing knowledge -> anomalies ->
# repair -> planning -> explanation).
#   python3 nb.py -h                         every command and setting
#   python3 nb.py -file ~/gits/moot/classify/diabetes.csv -acc -rules
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "!" is the class; "+" or "-" a goal; "X" skips the column.
import math, os, random, sys
from bisect import bisect_right
from collections import Counter
from types import SimpleNamespace as o
from cli import cli, coerce

HERE = os.path.dirname(os.path.abspath(__file__))
the = o(file=os.path.join(HERE, "../../etc/data/signals.csv"),
        seed=1, bins=5, k=4, m=2, test=.5, sd=.1)

# -- data (from enuf.py) --------------------------------------------------
Num = lambda: (0, 0, 0)                  # a number column: (n, mean, m2)
Sym = dict                               # a symbol column: {value: count}

def welford(num, v):
  n, mu, m2 = num
  n += 1; d = v - mu; mu += d / n
  return n, mu, m2 + d * (v - mu)

def pdf(num, v, lo=0):
  "How likely is v, given this Num's mean and sd (at least lo)?"
  sd = max(div(num), lo) + 1e-32
  z = (v - mid(num)) / sd
  return math.exp(-z * z / 2) / (sd * (2 * math.pi) ** .5)

def add(i, v):
  if v == "?": return i
  match i:
    case dict()      : i[v] = i.get(v, 0) + 1
    case (n, mu, m2) : return welford(i, v)
    case o(rows=_)   :
      i.rows += [v]
      i.cols.all = [add(c, x) for c, x in zip(i.cols.all, v)]
  return i

def mid(i): return i[1] if type(i) is tuple else max(i, key=i.get)
def div(i): return 0 if i[0] < 2 else (i[2] / (i[0] - 1)) ** .5

def Tbl(src):
  src = iter(src); names = next(src)
  i = o(rows=[], cols=o(names=names, all=[], x=[], y={}, klass=None))
  for at, s in enumerate(names):
    i.cols.all += [Num() if s[0].isupper() else Sym()]
    if s[-1] not in "+-!X": i.cols.x += [at]
    if s[-1] in "+-": i.cols.y[at] = s[-1] != "-"
    if s[-1] == "!": i.cols.klass = at
  for row in src: add(i, row)
  return i

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if line := line.strip(): yield [coerce(x) for x in line.split(",")]

def clone(tbl, rows=[]): return Tbl([tbl.cols.names] + rows)

def borders(col, xs, n):
  "Up to n bin edges for a number column; none for symbols."
  xs = [] if type(col) is dict else sorted(x for x in xs if x != "?")
  return list(dict.fromkeys(xs[j * len(xs) // n] for j in range(n) if xs))

def bin(bs, x):
  "The border that starts x's bin (symbols are their own bin)."
  return x if (x == "?" or not bs) else bs[max(0, bisect_right(bs, x) - 1)]

# -- cells: what a row knows ----------------------------------------------
def partial(tbl, d):
  "A full row from {name: value}; every other cell is '?'."
  row = ["?"] * len(tbl.cols.names)
  for name, v in d.items(): row[tbl.cols.names.index(name)] = v
  return row

def cells(tbl, row, ats=None):
  "(at, col, v) for every known value; row is a list, or a dict of names."
  row = row if type(row) is list else partial(tbl, row)
  for at in tbl.cols.x if ats is None else ats:
    if (v := row[at]) != "?": yield at, tbl.cols.all[at], v

# -- naive bayes ----------------------------------------------------------
def like(col, v, prior, whole):
  "One cell: how likely is v in this column? (whole: all classes' column)"
  match col:
    case dict():
      return (col.get(v, 0) + the.m * prior) / (sum(col.values()) + the.m)
    case _     : return pdf(col, v, the.sd * div(whole))

def likes(t, row, n, nh, k=1):
  "One class: log prior + the log like of every known cell."
  prior = (len(t.rows) + k) / (n + k * nh)
  return math.log(prior) + sum(
    math.log(like(c, v, prior, t.whole.cols.all[at]) + 1e-32)
    for at, c, v in cells(t, row))

def nb(tbl, rows):
  "One table per class; each knows `whole`, the table of all rows."
  whole, out = clone(tbl, rows), {}
  for r in rows: add(out.setdefault(r[tbl.cols.klass], clone(tbl)), r)
  for t in out.values(): t.whole = whole
  return out

def classify(klasses, row):
  "All classes: the one that likes this row best."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  return max(klasses, key=lambda kl: likes(klasses[kl], row, n, nh))

# -- explanation ----------------------------------------------------------
def why(klasses, row):
  "Each known cell's vote: + for the winner, - for the runner-up."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  score = lambda kl: likes(klasses[kl], row, n, nh)
  a, b = sorted(klasses, key=score, reverse=True)[:2]
  ta, tb = klasses[a], klasses[b]
  pa, pb = [(len(t.rows) + 1) / (n + nh) for t in (ta, tb)]
  w = lambda t, at, v, p: like(t.cols.all[at], v, p, t.whole.cols.all[at])
  votes = sorted(((math.log((w(ta, at, v, pa) + 1e-32) /
                            (w(tb, at, v, pb) + 1e-32)), at, v)
                  for at, _, v in cells(ta, row)), reverse=True)
  return a, b, votes

def ranges(tbl, rows, bins):
  "Fraction of rows holding each range (at, lo)."
  f = Counter()
  for r in rows:
    for at, _, v in cells(tbl, r): f[at, bin(bins[at], v)] += 1 / len(rows)
  return f

def selects(rule, row, bins):
  "Does row fall in every range (at, lo, score) of the rule?"
  return all(bin(bins[at], row[at]) == lo for at, lo, _ in rule)

def grow(tbl, kl, todo, rows, bins, power):
  "Add ranges, one per column, while the rule beats its precision so far."
  rule, n = [], sum(r[tbl.cols.klass] == kl for r in rows)
  best = n / len(rows)                       # start: the class's base rate
  for at, lo in todo:
    if len(rule) == the.k: break
    if at in [a for a, _, _ in rule]: continue
    new = rule + [(at, lo, power(at, lo))]
    hit = [r for r in rows if selects(new, r, bins)]
    p = sum(r[tbl.cols.klass] == kl for r in hit) / (len(hit) or 1)
    if len(hit) >= n ** .5 and p > best: rule, best = new, p
  return rule

def xplain(tbl, klasses, bins):
  "Per class: its rule, from the ranges common in it and rare elsewhere."
  rows, out = [r for t in klasses.values() for r in t.rows], {}
  for kl, t in klasses.items():
    b = ranges(tbl, t.rows, bins)
    r = ranges(tbl, [x for x in rows if x[tbl.cols.klass] != kl], bins)
    power = lambda at, lo: b[at, lo] ** 2 / (b[at, lo] + r[at, lo])
    todo = sorted(b, key=lambda x: -power(*x))
    out[kl] = grow(tbl, kl, todo, rows, bins, power)
  return out

def ruled(rules, row, bins):
  "The class whose rule's ranges, held by this row, score the most."
  score = {kl: sum(s for at, lo, s in rule if bin(bins[at], row[at]) == lo)
           for kl, rule in rules.items()}
  return max(score, key=score.get) if any(score.values()) else None

def cond(name, lo, bs):
  "A range as text: a bin runs from its border up to (not incl.) the next."
  if not bs: return f"{name}={lo}"
  hi = bs[bs.index(lo) + 1] if lo != bs[-1] else None
  if hi is None: return f"{name}>={lo:.4g}"
  if lo == bs[0]: return f"{name}<{hi:.4g}"
  return f"{lo:.4g}<={name}<{hi:.4g}"

def uses(rules, at, lo):
  "One slot per class: its letter if its rule uses this range, else '.'."
  used = lambda rule: any((a, l) == (at, lo) for a, l, _ in rule)
  return "".join(chr(97 + j) if used(rule) else "."
                 for j, rule in enumerate(rules.values()))

def show(tbl, rules, bins, w=8):
  "Two lines per used column: its ranges, then the classes using each."
  for j, kl in enumerate(rules): print(f"{chr(97 + j)} = {kl}")
  ats = sorted({at for rule in rules.values() for at, _, _ in rule})
  nw = max(len(tbl.cols.names[at]) for at in ats) + 1 if ats else 0
  for at in ats:
    los = bins[at] or sorted(tbl.cols.all[at])   # numbers: bins; symbols
    fmt = ".4g" if bins[at] else ""
    row = "".join(f"{lo:>{w}{fmt}}" for lo in los)
    print(f"{tbl.cols.names[at]:{nw}}" + row)
    print(" " * nw + "".join(f"{uses(rules, at, lo):>{w}}" for lo in los))

# -- commands: -x runs eg_x (see cli.py) ----------------------------------
def trainTest(rows, test=None):
  "Shuffled rows, split: the last `test` fraction is for testing."
  rows = rows[:]; random.shuffle(rows)
  cut = int(len(rows) * (1 - (the.test if test is None else test)))
  return rows[:cut], rows[cut:]

def load():
  random.seed(the.seed)
  t = Tbl(csv(the.file))
  return t, *trainTest(t.rows)

def eg_acc():
  "train on some rows, test on the rest: accuracy vs the majority class"
  t, train, test = load(); kl = nb(t, train)
  acc = sum(classify(kl, r) == r[t.cols.klass] for r in test) / len(test)
  most = Counter(r[t.cols.klass] for r in train).most_common(1)[0][0]
  base = sum(r[t.cols.klass] == most for r in test) / len(test)
  print(f"{os.path.basename(the.file)}: nb {100 * acc:.0f}%"
        f"  majority {100 * base:.0f}%"
        f"  ({len(train)} train, {len(test)} test)")

def xval(rows, repeats=5, folds=2):
  "5x2 cross-validation: each repeat shuffles, then each half tests."
  for _ in range(repeats):
    rows = rows[:]; random.shuffle(rows); n = len(rows) // folds
    for j in range(folds):
      yield rows[:j * n] + rows[(j + 1) * n:], rows[j * n:(j + 1) * n]

def eg_xval():
  "5x2 cross-validation: mean (sd) accuracy, nb vs the majority class"
  random.seed(the.seed); t = Tbl(csv(the.file)); y = t.cols.klass
  accs, bases = [], []
  for train, test in xval(t.rows):
    kl = nb(t, train)
    most = Counter(r[y] for r in train).most_common(1)[0][0]
    accs += [100 * sum(classify(kl, r) == r[y] for r in test) / len(test)]
    bases += [100 * sum(r[y] == most for r in test) / len(test)]
  sd = lambda xs: (sum((x - sum(xs) / len(xs)) ** 2 for x in xs)
                   / (len(xs) - 1)) ** .5
  print(f"{os.path.basename(the.file):40} nb {sum(accs) / 10:5.1f} "
        f"({sd(accs):4.1f})  majority {sum(bases) / 10:5.1f}")

def binsOf(t, rows):
  return {at: borders(t.cols.all[at], [r[at] for r in rows], the.bins)
          for at in t.cols.x}

def eg_rules():
  "each class's rule, then all rules on one map"
  t = Tbl(csv(the.file))
  bins = binsOf(t, t.rows)
  rules = xplain(t, nb(t, t.rows), bins)
  for kl, rule in rules.items():
    print(f"{kl}: " + " and ".join(cond(t.cols.names[at], lo, bins[at])
                                   for at, lo, _ in rule))
  print(); show(t, rules, bins)

def eg_why():
  "why nb called the first test row what it did"
  t, train, test = load(); kl = nb(t, train); r = test[0]
  a, b, votes = why(kl, r)
  print(f"{a} over {b} (really {r[t.cols.klass]}):")
  for w, at, v in votes: print(f"  {w:+6.2f}  {t.cols.names[at]} = {v}")

def eg_partial():
  "classify from only the first two x columns of the first test row"
  t, train, test = load(); kl = nb(t, train)
  d = {t.cols.names[at]: test[0][at] for at in t.cols.x[:2]}
  print(d, "=>", classify(kl, d))

if __name__ == "__main__": cli(the, globals())
