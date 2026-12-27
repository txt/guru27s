#!/usr/bin/env python3 -B
# plugins.py : BAGGER (after Winston): bag a grocery order, by rule. The
# engine is core.py; this file is the rules, and what they act on.
# Facts come from csv files (in -dir):
#   order.csv   what was bought         stock.csv  each product's size;
#   size.csv    the room a size takes              a bottle? frozen?
# Working memory is two tables. item: the order, joined to what stock
# and size say of it (bag 0 = not yet bagged). bag: none, at first.
# Four groups of rules, run in this order: check the order; bag the
# large items, then the medium, then the small. In a group, rules are
# tried top down. A group ends when none of its rules can fire: so no
# rule is needed to say "done with the large items".
# To add a rule: write its Then (if new); add a Rule to its group.
#   Rule(name, If=(tables, test), Unless=(tables, test), Then=function)
#   python3 plugins.py -h        every command and setting
#   python3 plugins.py --bag     bag the order: each rule fired; the bags
#   python3 plugins.py --all     run every check
import os
from types import SimpleNamespace as o
from core import the, Rule, run                 # core finds qry for us
from qry import qry, tables, c, And, Eq, Ge
from cli import cli

vars(the).update(                    # to core's settings, add ours
  dir=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "../../etc/data/bagger"),    # the csv files
  space=10)                          # room in a new bag

# -- wm : working memory, from the csv files ------------------------------
def items(T, order):
  "Each thing ordered, with what stock and size say of it; not bagged."
  return list(qry(order,
    join=[(T.stock, Eq(T.order.name, T.stock.name)),
          (T.size, Eq(T.stock.size, T.size.size))],
    select=dict(name=T.order.name, size=T.stock.size, room=T.size.room,
                bottle=T.stock.bottle, frozen=T.stock.frozen,
                bag=0, wrap="no")))

def Order(dir, space=10):
  "The order's items; no bags yet; the room a new bag has."
  T = tables(dir)
  return o(T=T, item=items(T, T.order), bag=[], space=space)

# -- then : what rules do. Each gets wm, and the rows it fired on ---------
def pepsi(wm, item):
  wm.item[:0] = items(wm.T, [{wm.T.order.name: "pepsi"}])
  return "chips, but no pepsi: add a bottle of pepsi"

def newBag(wm, item):
  wm.bag += [dict(id=len(wm.bag) + 1, space=wm.space, holds="")]
  return f"start bag {len(wm.bag)} (capacity {wm.space})"

def put(wm, item, bag):
  item["bag"] = bag["id"]; bag["space"] -= item["room"]
  bag["holds"] += " " + item["name"]
  return (f"put {item['name']} in bag {bag['id']}"
          f" (space left {bag['space']})")

def wrap(wm, item):
  item["wrap"] = "yes"
  return f"put {item['name']} in a freezer bag"

# -- if : tests on an item row, or on an item row and a bag row -----------
def loose(size): return And(Eq(c.size, size), Eq(c.bag, 0))
def fits(size): return And(loose(size), Ge(c.space, c.room))
ROOM = ("bag", Ge(c.space, c.room))  # as an Unless: no bag has room

GROUPS = dict(
  check=[
    Rule("B1 chips, no pepsi",
         If=("item", Eq(c.name, "chips")),
         Unless=("item", Eq(c.name, "pepsi")),
         Then=pepsi)],
  large=[
    Rule("B3 large bottle first",
         If=("item bag", And(fits("large"), Eq(c.bottle, "yes"))),
         Then=put),
    Rule("B4 large item",
         If=("item bag", fits("large")),
         Then=put),
    Rule("B5 new bag for large",
         If=("item", loose("large")),
         Unless=ROOM,
         Then=newBag)],
  medium=[
    Rule("B7 wrap frozen",
         If=("item", And(loose("medium"), Eq(c.frozen, "yes"),
                         Eq(c.wrap, "no"))),
         Then=wrap),
    Rule("B8 medium item",
         If=("item bag", fits("medium")),
         Then=put),
    Rule("B9 new bag for medium",
         If=("item", loose("medium")),
         Unless=ROOM,
         Then=newBag)],
  small=[
    Rule("B11 small item",
         If=("item bag", fits("small")),
         Then=put),
    Rule("B12 new bag for small",
         If=("item", loose("small")),
         Unless=ROOM,
         Then=newBag)])

# -- eg : commands --------------------------------------------------------
def eg_items():
  "working memory at the start: the order, joined to stock and size"
  wm = Order(the.dir, the.space)
  for r in wm.item: print(" ", *[f"{v:9}" for v in r.values()])
  assert len(wm.item) == 6 and wm.item[2]["room"] == 4 and not wm.bag

def eg_bag():
  "bag the order: each rule fired, in order; then what each bag holds"
  wm = Order(the.dir, the.space)
  for group, name, said in run(GROUPS, wm, the.steps):
    print(f"  {group:7} {name:22} {said}")
  print()
  for b in wm.bag:
    print(f"  bag {b['id']} (space left {b['space']}):{b['holds']}")

def eg_same():
  "bags of 10 hold what Winston's did: pepsi and milk under the ice-cream"
  wm = Order(the.dir, 10)
  said = [name[:3].strip() for _, name, _ in run(GROUPS, wm, the.steps)]
  print(" ", *said)
  assert said == "B1 B5 B3 B3 B5 B4 B7 B7 B8 B8 B11 B11".split()
  assert [b["holds"] for b in wm.bag] == [" pepsi milk ice-cream",
                                          " cereal peas bread chips"]

def eg_any():
  "other orders: all gets bagged, no bag overfull, none started early"
  wm = Order(the.dir, 10)
  for names in ["cereal milk pepsi", "soap " * 12 + "eggs eggs eggs",
                "bread bread", "peas chips pepsi " + "cereal " * 5]:
    wm.item = items(wm.T, [{wm.T.order.name: s} for s in names.split()])
    wm.bag = []
    n = len(list(run(GROUPS, wm, the.steps)))
    room = sum(r["room"] for r in wm.item)
    print(f"  {len(wm.item):3} items {n:3} rules fired",
          [b["space"] for b in wm.bag])
    assert all(r["bag"] for r in wm.item)
    assert all(b["space"] >= 0 for b in wm.bag)
    assert sum(b["space"] for b in wm.bag) == 10 * len(wm.bag) - room

def eg_all():
  "run every check"
  for k, f in list(globals().items()):
    if k.startswith("eg_") and k != "eg_all": print("#", k[3:]); f()

def main(): cli(the, globals())

if __name__ == "__main__": main()
