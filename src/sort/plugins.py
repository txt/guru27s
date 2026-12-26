#!/usr/bin/env python3 -B
# plugins.py : what the sorting duel races. SORTS: ways to sort a list,
# in place; each a generator (see core.py). ITEMS: kinds of list to
# sort; each makes n items, 1 to n. To add one: write the function; add
# it to its dict. Any magic number in here is a setting in `the`.
# A duel runs two sorters on the same items, seed after seed, and asks:
# is one cheaper (fewer compares), or are they the same?
#   python3 plugins.py -h            every command and setting
#   python3 plugins.py --compare     every sorter, many seeds
#   python3 plugins.py --grid        every kind of items, every sorter
#   python3 plugins.py --duel        -how against -vs: same, or cheaper?
#   python3 plugins.py --tui         the duel, as a screen (tui.py)
import random
from core import sorting, spark, the            # core finds src/ for us
from lib import cli
from duel import Task, commands

vars(the).update(                    # to core's settings, add ours
  seed=1, repeats=20,                # the first seed; seeds in a round
  items="shuffled",                  # which of ITEMS to sort
  how="quick", vs="insert",          # the two sorters: A and B
  shrink=2,                          # shell: each pass, gap / shrink
  swaps=10,                          # nearly: one swap per so many items
  kinds=4)                           # few: how many different values

# -- sorts ----------------------------------------------------------------
def bubble(a):
  "Swap neighbours that are out of order; sweep again, and again."
  for n in range(len(a) - 1, 0, -1):
    for i in range(n):
      yield i, i + 1
      if a[i] > a[i + 1]: a[i], a[i + 1] = a[i + 1], a[i]

def select(a):
  "Find the smallest of what is left; put it next."
  for i in range(len(a) - 1):
    lo = i
    for j in range(i + 1, len(a)):
      yield lo, j
      if a[j] < a[lo]: lo = j
    a[i], a[lo] = a[lo], a[i]

def insert(a, gap=1):
  "Walk each item left (gap steps at a time), past all that are bigger."
  for i in range(gap, len(a)):
    j = i
    while j >= gap:
      yield j - gap, j
      if a[j - gap] <= a[j]: break
      a[j - gap], a[j] = a[j], a[j - gap]; j -= gap

def shell(a):
  "Insert, with wide gaps first: far-off items get home in few moves."
  gap = len(a)
  while gap > 1:
    gap = max(1, min(gap - 1, int(gap / the.shrink)))
    yield from insert(a, gap)

def merge(a, lo=0, hi=None):
  "Sort each half; then zip the halves together, smallest first."
  hi = len(a) if hi is None else hi
  if hi - lo > 1:
    mid = (lo + hi) // 2
    yield from merge(a, lo, mid)
    yield from merge(a, mid, hi)
    left, right, i, j = a[lo:mid], a[mid:hi], 0, 0
    for k in range(lo, hi):
      if i < len(left) and j < len(right): yield k, mid + j
      if j == len(right) or i < len(left) and left[i] <= right[j]:
        a[k] = left[i]; i += 1
      else: a[k] = right[j]; j += 1

def heap(a):
  "Make a heap (parents bigger than kids); then pull the biggest off."
  def sift(i, n):
    while (kid := 2 * i + 1) < n:
      if kid + 1 < n:
        yield kid, kid + 1
        if a[kid + 1] > a[kid]: kid += 1
      yield i, kid
      if a[i] >= a[kid]: return
      a[i], a[kid] = a[kid], a[i]; i = kid
  for i in range(len(a) // 2 - 1, -1, -1): yield from sift(i, len(a))
  for n in range(len(a) - 1, 0, -1):
    a[0], a[n] = a[n], a[0]; yield from sift(0, n)

def quick(a, lo=0, hi=None):
  "Split around the last item (the pivot); sort each side the same way."
  hi = len(a) - 1 if hi is None else hi
  if lo < hi:
    p = lo
    for j in range(lo, hi):
      yield j, hi
      if a[j] < a[hi]: a[p], a[j] = a[j], a[p]; p += 1
    a[p], a[hi] = a[hi], a[p]
    yield from quick(a, lo, p - 1)
    yield from quick(a, p + 1, hi)

SORTS = {f.__name__: f for f in [bubble, select, insert, shell, merge,
                                 heap, quick]}

# -- items : the lists to sort; each makes n items, 1 to n ----------------
def ordered(n):  return list(range(1, n + 1))
def reversed_(n): return ordered(n)[::-1]
def shuffled(n): return random.sample(ordered(n), n)
def few(n):
  "Only a few different values, each many times."
  return [random.randint(1, the.kinds) * n // the.kinds for _ in range(n)]
def nearly(n):
  "In order, but for a few pairs that have swapped places."
  a = ordered(n)
  for _ in range(n // the.swaps + 1):
    i, j = random.randrange(n), random.randrange(n)
    a[i], a[j] = a[j], a[i]
  return a

ITEMS = dict(shuffled=shuffled, ordered=ordered, reversed=reversed_,
             nearly=nearly, few=few)

# -- task : what the duel runs --------------------------------------------
def Sort():
  "Sort -n of -items. Cost: the compares it took."
  def trial(how, seed):
    random.seed(seed)
    yield from sorting(SORTS[how], ITEMS[the.items](the.n))
  def say(s): return f"{s.n:6} compares  {spark(s.a)}"
  return Task(SORTS, dict(items=list(ITEMS)), trial=trial, say=say,
              up=False, won="is CHEAPER", lo=the.n - 1, hi=the.n ** 2,
              hz=10, top=40960,
              note="cost: compares to sort; fewer is better")

def main(): cli(the, commands(the, Sort))

if __name__ == "__main__": main()
