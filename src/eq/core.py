# core.py : write qualitative rules as Python. To run them, see qual.py.
#   a == b - c    a depends on b and c: it moves with b, against c
# Each name is down, std or up (-1, 0, 1). Up plus down could be anything.

class Expr:
  def __init__(i, op, *kids): i.op, i.kids = op, kids

  def __add__(i, j):  return Expr("+", i, j)    # x + 3
  def __radd__(i, j): return Expr("+", j, i)    # 3 + x
  def __sub__(i, j):  return Expr("-", i, j)
  def __rsub__(i, j): return Expr("-", j, i)
  def __neg__(i):     return Expr("-", 0, i)
  def __eq__(i, j):   return rule("==", i, j)   # a == b + x: a rule

  def __bool__(i): raise TypeError("symbolic; has no truth value")
  def __repr__(i): return f"({i.kids[0]} {i.op} {i.kids[1]})"

class Var(Expr):
  def __init__(i, name): i.name = name
  def __repr__(i): return i.name

# -- rules ----------------------------------------------------------------
RULES = []                       # every ==, in the order written

def rule(op, x, y):
  "Make a rule; remember it."
  if isinstance(x, Expr) and not isinstance(x, Var):
    raise TypeError(f"left of == must be one name, not {x}")
  RULES.append(Expr(op, x, y)); return RULES[-1]

def atoms(names):
  "One Var per word."
  return map(Var, names.split())

# -- qualitative values ---------------------------------------------------
VALS = {-1: "down", 0: "std", 1: "up"}

def sign(n): return (n > 0) - (n < 0)

def qual(op, x, y):
  "All the values that x op y might have."
  y = {"+": y, "-": -y}[op]
  return list(VALS) if x and x == -y else [sign(x + y)]
