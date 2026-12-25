# lib.py : tricks that know nothing about tables or learners.
#   coerce(s)     a string as an int, float or bool, if it looks like one
#   csv(file)     each line of a csv file, as a list of coerced cells
#   same(xs, ys)  are two lists of numbers too alike to tell apart?
#   cli(the, g)   a command line in the style of enuf.py. In a script:
#     the = o(games=1000, seed=1)          # every setting
#     def eg_match(): "Play a match."      # every command: no arguments
#     if __name__ == "__main__": cli(the, globals())
# Then "-games 50 --match" sets the.games, then runs eg_match(). A boolean
# setting needs no value: "-each" flips the.each. Words run left to
# right, so settings go before the commands that use them.
# -h lists the commands and the settings.
import os, sys

def coerce(s):
  for f in [int, float]:
    try: return f(s)
    except ValueError: pass
  return {"True": True, "False": False}.get(s, s.strip())

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if line := line.strip(): yield [coerce(x) for x in line.split(",")]

def same(xs, ys, cliff=.195, conf=1.36):
  "True if two lists differ by little (Cliff's delta) or by chance (KS)."
  n, m = len(xs), len(ys)
  more = sum((x > y) - (x < y) for x in xs for y in ys)
  if abs(more) / (n * m) <= cliff: return True
  def cdf(zs, v): return sum(z <= v for z in zs) / len(zs)
  gap = max(abs(cdf(xs, v) - cdf(ys, v)) for v in xs + ys)
  return gap / ((n + m) / (n * m)) ** .5 <= conf

def cli(the, g):
  "--x runs eg_x(); -key value sets the.key (and -flag flips); -h = help."
  args = sys.argv[1:] or ["-h"]
  while args:
    k = args.pop(0).lstrip("-")
    if k == "h":
      for name, f in g.items():
        if name.startswith("eg_"): 
          print(f"  --{name[3:]:10} {f.__doc__ or ''}")
      for key, v in vars(the).items(): print(f"  -{key:10} {v}")
    elif f := g.get("eg_" + k): f()
    elif type(v := vars(the).get(k)) is bool: setattr(the, k, not v)
    elif k in vars(the) and args: setattr(the, k, coerce(args.pop(0)))
    else: sys.exit(f"unknown -{k} (try -h)")
