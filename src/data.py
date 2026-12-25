# data.py : the simplest data model: Num, Sym, and tables of them (from
# enuf). A csv's first row names the columns. Upper case = number. A
# name ending in "+" or "-" is a goal (more, or less, is better); "!"
# is the class; "X" skips the column.
import math
from types import SimpleNamespace as o

Sym = dict                           # a symbol column: {value: count}
def Num(): return (0, 0, 0)          # a number column: (n, mean, m2)

def add(i, v):
  "Update a Sym, a Num or a Tbl with v; skips '?'. Returns the update."
  if v == "?": return i
  match i:
    case dict()      : i[v] = i.get(v, 0) + 1
    case (n, mu, m2) :
      n += 1; d = v - mu; mu += d / n
      return n, mu, m2 + d * (v - mu)
    case o(rows=_)   :
      i.rows += [v]
      i.cols.all = [add(c, x) for c, x in zip(i.cols.all, v)]
  return i

def sd(num): return 0 if num[0] < 2 else (num[2] / (num[0] - 1)) ** .5

def Tbl(src):
  "Rows + cols. Names: Upper = Num; ends + or - = goal, ! class, X skip."
  src = iter(src); names = next(src)
  i = o(rows=[], cols=o(names=names, all=[], x=[], y={}, klass=None))
  for at, s in enumerate(names):
    i.cols.all += [Num() if s[0].isupper() else Sym()]
    if s[-1] not in "+-!X": i.cols.x += [at]
    if s[-1] in "+-": i.cols.y[at] = s[-1] == "+"
    if s[-1] == "!": i.cols.klass = at
  for row in src: add(i, row)
  return i

def clone(tbl, rows=()):
  "A new table with tbl's columns, holding rows."
  return Tbl([tbl.cols.names, *rows])

def disty(tbl, row):
  "Distance of row's goals to the ideal (0 if less is better, else 1)."
  d = 0
  for at, goal in tbl.cols.y.items():
    num = tbl.cols.all[at]
    z = max(-3, min(3, (row[at] - num[1]) / (sd(num) + 1e-32)))
    d += (1 / (1 + math.exp(-1.7 * z)) - goal) ** 2
  return (d / len(tbl.cols.y)) ** .5
