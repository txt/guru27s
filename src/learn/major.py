#!/usr/bin/env python3 -B
# major.py : the smallest learner there is. Guess the commonest class.
# Two wishes: "what is this?" and "how often is that right?"
#   python3 major.py FILE      (a csv; the class column ends in "!")
import random, sys
from collections import Counter
from nb import csv, Tbl

def load(file):
  "The column names, the rows, and which column is the class."
  names, *rows = csv(file)
  return names, rows, [j for j, s in enumerate(names) if s[-1] == "!"][0]

def commonest(rows, y):
  "Learn: the label seen most often. That one word is the whole model."
  return Counter(r[y] for r in rows).most_common(1)[0][0]

def guess(label, row):
  "What is this? Whatever we saw most."
  return label

def right(label, rows, y):
  "How often is that right? The share of rows guessed correctly."
  return sum(guess(label, r) == r[y] for r in rows) / len(rows)

def commonest2(tbl):                   # chapter 2: the same, on a Tbl
  "The class column is a Sym, {label: count}: take its biggest."
  s = tbl.cols.all[tbl.cols.klass]; return max(s, key=s.get)

if __name__ == "__main__":
  names, rows, y = load(sys.argv[1])
  random.seed(1); random.shuffle(rows)
  half = len(rows) // 2; train, test = rows[:half], rows[half:]
  label = commonest(train, y)
  print(f"what is this?  {guess(label, test[0])}")
  print(f"how often is that right?  {right(label, test, y):.0%}"
        f" of {len(test)} new rows")
  assert label == commonest2(Tbl([names] + train))   # both agree
