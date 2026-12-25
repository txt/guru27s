# Four tricks that make qry.py faster

`theory.md` ends on a hard number: `qry` is 30 to 50 times slower than
the same query written by hand. This file is the other half of that
story. It takes four standard tricks from the database textbooks, writes
each in a few lines, says when each is safe, and measures what each one
buys.

The code is in `tricks.py`. No query changes, and neither do the verbs
in `qry.py`. To see every number below on your own machine:

    python3 tricks.py --same     every demo: the same rows, with the tricks
    python3 tricks.py --each     one query: each trick alone, then all four
    python3 tricks.py --big      trick 5 again, as groups grow

(There is a trick 1: compile each expression into real Python, once.
It is the biggest single win, and it is left out here because it needs
`eval` or a closure for every expression, and this code uses neither.
The numbering is kept so that the tricks keep their names.)

## How to be good at this

Making code faster is a method, not a talent. Every trick below follows
the same six steps:

    1. measure     find where the time really goes; do not guess
    2. name it     say, in one sentence, what work is being wasted
    3. rewrite     change the query before it runs, so the waste is gone
    4. say when    write down when the rewrite is safe; make that an "if"
    5. check       the fast answer must equal the slow answer, exactly
    6. measure     again; keep the trick only if the number moved

Step 5 is the one beginners skip. The slow version is the best test
there is: it is short, it is obviously right, and it answers every
question. So keep it, and compare against it for ever.

## Why any of this is possible

A `qry` query is data: nested tuples that say what is wanted and nothing
about how. So a program can read a query before any row moves. One small
function does the reading. It lists every string in a query, which is
every column name (and every string constant):

```python
def names(x):
  "Every string in a query: its column names (and its constants)."
  if type(x) in SEQ: return [s for y in x for s in names(y)]
  if type(x) is dict: return names(list(x.values()))
  return [x] if type(x) is str else []
```

Everything below is built on that.

## The running example

Units bought by each German customer. Three tables, a filter, a group
and a sort:

```python
def german(T, f=qry, **kw):
  "Units bought per German customer: three tables, where, group, sort."
  return list(f(T.item, **kw,
                join=[(T.ord, Eq(T.item.ord, T.ord.id)),
                      (T.cust, Eq(T.ord.cust, T.cust.id))],
                where=Eq(T.cust.country, "Germany"),
                group=(T.cust.name, dict(units=Sum(c.qty))),
                sort=Neg(c.units)))
```

Plain `qry` answers in 6.91 milliseconds. Written by hand (see
`hardGerman` in `tricks.py`) it takes 0.15: `qry` is 46 times slower.

## Trick 2: look names up once, not once per row

**Also called** binding, or name resolution.

**The waste.** `c.qty` is the short name `qty`. To find its column, `ev`
scans the keys of the row for one that ends in `.qty`. It does that for
every name, on every row, and gets the same answer every time.

**The rewrite.** Do the scan once, on the column names of the tables,
and put the full name into the query:

```python
def full(x, cols):
  "x again, with each short column name swapped for its full one."
  if type(x) in SEQ: return type(x)(full(y, cols) for y in x)
  if type(x) is dict: return {k: full(v, cols) for k, v in x.items()}
  ks = [k for k in cols if type(x) is str and k.endswith("." + x)]
  return ks[0] if len(ks) == 1 else x
```

So `Sum(c.qty)` becomes `Sum("item.qty")` before the first row is read,
and `ev` finds it with one dictionary lookup.

**Safe when** the name is used on rows that come straight from tables:
in `join`, in `where`, and inside the aggregates of `group`. It is not
safe everywhere. The name a query groups by, and the names in `select`,
become the column headings of the answer, so changing them would change
the answer. And after a `group`, a name like `c.units` is an aggregate,
not a column of any table. `fast` (below) leaves all of those alone.

**The gain here:** 6.91 to 6.34 milliseconds, 1.1 times faster. Small,
because this query has only one short name that the trick may touch.
In `theory.md`, on a bare `where`, the full name was twice as fast as
the short one.

## Trick 3: carry only the columns the query names

**Also called** projection pushdown.

**The waste.** A join glues rows together with `{**x, **y}`, which
copies every column of both. One joined row of item, ord and cust has 30
columns. This query names seven of them.

**The rewrite.** Ask `names` which columns the query mentions, and drop
the rest of each table before the join:

```python
def narrow(rows, want):
  "The rows again, keeping only the columns named in want."
  ks = [k for r in rows[:1] for k in r
        if k in want or k.split(".")[-1] in want]
  return [{k: r[k] for k in ks} for r in rows]
```

**Safe when** the query has a `select` or a `group`. Those fix the
columns of the answer, so no dropped column can be missed. Without
either, the answer is the whole row and nothing may be dropped.

**The gain here:** 6.91 to 3.95 milliseconds, 1.7 times faster.

## Trick 4: filter before joining

**Also called** predicate pushdown, or selection pushdown.

**The waste.** `qry` joins first and filters second. Here it builds all
2155 joined rows, then throws away every row whose customer is not
German. Only 11 of the 91 customers are.

**The rewrite.** Split the `where` at its `And`s. If a part names
columns of just one table, run it on that table now, before the join:

```python
def push(tabs, where):
  "Filter each table by the parts of where that name only it."
  rest = []
  for part in where[1:] if where[0] == "And" else [where]:
    hits = [i for i, t in enumerate(tabs)
            if any(key(r, s) for r in t[:1] for s in names(part))]
    if len(hits) != 1: rest += [part]
    else: tabs[hits[0]] = [r for r in tabs[hits[0]] if ev(part, r)]
  return rest
```

What cannot be pushed (a part that names two tables, or none, or
anything under an `Or`) is handed back, to be run after the join as
before.

**Safe when** the joins only keep rows that match, which is the only
kind of join `qry` has. Then dropping a row early and dropping it late
give the same answer. (With an outer join, which keeps unmatched rows,
this trick can be wrong. That is why real planners are careful.)

**The gain here:** 6.91 to 2.70 milliseconds, 2.6 times faster. This
one depends on the data: the fewer rows the filter keeps, the more it
saves.

## Trick 5: aggregate as you go

**Also called** streaming aggregation, or a fold.

**The waste.** `group` in `qry.py` collects every row of every group
into a list, and only then adds them up. Worse, it grows each list with
`d.get(k, []) + [r]`, which copies the list for every new row. For a
group of n rows that is about n * n / 2 copies.

**The rewrite.** Keep two numbers per aggregate, a count and a running
total, and update them as each row goes by. No row is kept:

```python
def group(rows, by, **aggs):
  "As qry's group, but each group keeps a running total, not its rows."
  d = {}
  for r in rows:
    k = ev(by, r)
    if k not in d: d[k] = {}
    for name, (a, x) in aggs.items():
      v = ev(x, r)
      d[k][name] = step(a, v, *d[k][name]) if name in d[k] else (1, v)
  for k, acc in d.items():
    yield {by: k} | {name: report(a, *acc[name])
                     for name, (a, _) in aggs.items()}

def step(a, v, n, x):
  "The running (count, total) of aggregate a, after one more value v."
  if a == "Min": return n + 1, min(x, v)
  if a == "Max": return n + 1, max(x, v)
  return n + 1, (x if a == "Count" else x + v)

def report(a, n, x):
  "What aggregate a says, given its final count n and total x."
  return n if a == "Count" else x / n if a == "Mean" else x
```

**Safe when** every aggregate can be worked out from a running total.
Count, sum, min, max and mean can. A median cannot: it needs all the
values. One more caution, for sums of decimals: Python's `sum` corrects
its rounding errors as it goes and `x + v` does not, so the two can
differ in the last digit. The demos sum whole numbers, and match
exactly.

**The gain here:** none. 6.91 to 6.93 milliseconds. The groups in this
query hold about 30 rows each, and copying a list of 30 costs nothing.
The trick starts to pay when groups get big (`--big`: units per
product, over the item table repeated 1, 10 and 100 times):

      rows  per group    qry msecs  trick 5 msecs  faster
    ------  ---------  -----------  -------------  ------
      2155         27         3.37           3.51    1.0x
     21550        279        37.71          34.91    1.1x
    215500       2798       873.62         352.42    2.5x

Read the columns downwards. Ten times the rows cost trick 5 ten times
the time. The last step cost `qry` 23 times the time: that is the
n * n showing. A trick that buys nothing today can be the one that
matters at ten times the data, and the only way to know is to measure
at more than one size.

## All four together

`fast` takes the same arguments as `qry` and returns the same rows. It
applies each trick where its "safe when" holds, then hands what is left
to the ordinary verbs:

```python
def fast(rows, tricks="2345", **kw):
  "The same rows as qry(rows, **kw), sooner. tricks: which ones to use."
  joins = kw.pop("join", [])
  joins = joins if type(joins) is list else [joins]
  tabs = [list(rows)] + [list(t) for t, _ in joins]
  ons = [on for _, on in joins]
  cols = [k for t in tabs for r in t[:1] for k in r]
  if "2" in tricks:                  # safe wherever a verb sees table rows
    ons = full(ons, cols)
    for v in ["where"] + ["sort"] * ("group" not in kw):
      if v in kw: kw[v] = full(kw[v], cols)
    if "group" in kw: kw["group"] = (kw["group"][0],
                                     full(kw["group"][1], cols))
  if "4" in tricks and "where" in kw:   # safe: these joins drop no rows
    rest = push(tabs, kw.pop("where"))
    if rest: kw["where"] = Expr(("And", *rest))
  if "3" in tricks and joins and ("select" in kw or "group" in kw):
    want = set(names([kw, ons]))     # safe: the answer's columns are fixed
    tabs = [narrow(t, want) for t in tabs]
  rows = qry(tabs[0], join=list(zip(tabs[1:], ons)),
             **{k: kw.pop(k) for k in ["where"] if k in kw})
  if "5" in tricks and "group" in kw:
    by, aggs = kw.pop("group"); rows = group(rows, by, **aggs)
  return qry(rows, **kw)
```

Each "safe when" from above is a test in that function.

On the running example (`--each`):

    what                      msecs  faster
    -----------------------  ------  ------
    plain qry                  6.91
    trick 2  names once        6.34    1.1x
    trick 3  fewer columns     3.95    1.7x
    trick 4  filter first      2.70    2.6x
    trick 5  running totals    6.93    1.0x
    all four                   2.18    3.2x
    by hand                    0.15   46.6x

On every demo (`--same`, which first checks that both return the same
rows):

    demo            rows  qry msecs  fast msecs  faster
    --------------  ----  ---------  ----------  ------
    1_where           11       0.16        0.12    1.4x
    2_sort             5       0.08        0.05    1.7x
    3_distinct        21       1.43        0.89    1.6x
    4_compute         10       0.22        0.12    1.8x
    5_and_or           5       0.25        0.11    2.3x
    6_group           21       0.21        0.13    1.6x
    7_join            77       0.14        0.13    1.1x
    8_clash           14       0.07        0.09    0.8x
    9_joins            3       9.57        4.07    2.4x

## What the tricks did not buy

Be honest about the result.

- **The gap shrank; it did not close.** The running example went from
  46 times slower than hand-written code to 14 times slower.
- **The gains do not multiply.** 1.1 x 1.7 x 2.6 is 4.9, and all four
  together gave 3.2. Once trick 4 has thrown most rows away, there is
  less left for trick 3 to save.
- **One demo got slower.** `fast` copies each table into a list and
  reads the query before it starts. On a query that takes 0.07
  milliseconds (demo 8) that set-up costs more than it saves.
- **`fast` is not lazy.** It reads every table in full before the
  first row comes out, so a `limit` no longer stops the reading early.
- **The name a query groups by is still looked up on every row.** It
  is also the answer's column heading, so trick 2 may not rename it.
  The fix is to keep the heading and the lookup apart, and it is not
  done here.
- **What is left is `ev`.** Every value on every row is still found by
  walking a tuple. That is trick 1's job.

## Lessons

- **Measure first.** Two guesses in this story were wrong. "Generators
  are slow" was wrong (`theory.md`). "Streaming the aggregates will
  help" was wrong too, at this size.
- **One waste, one trick, one small function.** `full`, `narrow`,
  `push` and `group` are about ten lines each, or fewer. If a
  speed-up needs a hundred, the waste has not been named clearly yet.
- **Every trick has a "safe when".** A rewrite that is right for most
  queries is a bug. Write the condition down, and make it an `if`.
- **Keep the slow version as the judge.** `--same` runs every demo
  both ways and compares the rows. A trick that drops a column the
  query needs, or renames a heading, fails it at once.
- **Leave the language alone.** The tricks live in their own file.
  `qry.py` is still the short, plain definition of what a query
  means; `tricks.py` is one opinion about how to run it.
- **Know when to stop.** The slowest demo now takes 4 milliseconds.
  Nobody is waiting for it.
