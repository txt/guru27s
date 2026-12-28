# qual.py : qualitative models, as a special case of do.py.
from core  import RULES, VALS, Expr, Var, atoms, qual, sign
from do    import best, do, ok, worlds

@do
def hold(wm, r):
  "Make rule r true, by giving both its sides some value v."
  return [agree(r, v, chase) for v in VALS for chase in (True, False)]

@do
def agree(wm, r, v, chase):
  return want(r.kids[0], v, False), want(r.kids[1], v, chase)

@do
def want(wm, e, v, chase):
  "Make e have the value v. If chase, use e's rules to say why."
  if not isinstance(e, Expr): ok(sign(e) == v)
  elif not isinstance(e, Var):
    return [split(e, x, y, chase) for x in VALS for y in VALS
            if v in qual(e.op, x, y)]
  elif e.name in wm: ok(wm[e.name] == v)
  else:
    wm[e.name] = v
    return [want(r.kids[1], v, chase) for r in RULES
            if chase and r.kids[0].name == e.name] or None

@do
def split(wm, e, x, y, chase):
  return want(e.kids[0], x, chase), want(e.kids[1], y, chase)

@do
def goal(wm, k, v): return [want(Var(k), v, c) for c in (True, False)]

def show(facts={}, goals={}, n=100):
  "Print each world, and the rules it had to give up."
  print("\nfacts", facts, "goals", goals)
  goals = [goal(k, v) for k, v in goals.items()]
  rules = [hold(r) for r in RULES]
  for done, seen in worlds([goals, rules], facts, n).items():
    print(" ", *[k + "=" + ("any" if len(vs) == len(VALS) else
                            "|".join(VALS[v] for v in sorted(vs)))
                 for k, vs in sorted(seen.items())])
    for s in goals + rules:
      if s.id not in done: print("      but not", *s.args)

if __name__ == "__main__":
  speed, pressure, defects, morale = atoms("speed pressure defects morale")

  speed   == pressure
  speed   == -defects
  defects == pressure
  morale  == speed - pressure

  show(facts=dict(pressure=1))
  show(facts=dict(pressure=1), goals=dict(morale=1))

  print("\nbest, if the goal pays 5 and each rule pays 1")
  want_up = goal("morale", 1)
  print(best([want_up] + [hold(r) for r in RULES],
             lambda s: 5 if s is want_up else 1, dict(pressure=1), n=64))
