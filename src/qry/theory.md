# Why qry.py looks like this

`qry.py` is a query language whose every verb is a Python generator.
Calling `qry(...)` runs nothing. It wires generators together and hands
back the last one; rows only move when something loops over it.

This is not a new idea. It is one of the oldest in databases, rebuilt
here in miniature.

## The idea has a name

**The Volcano iterator model** (Goetz Graefe, published 1994). Every
relational operator is an iterator with `open`, `next` and `close`. A
query is a tree of them, and rows are pulled through one at a time.
PostgreSQL, MySQL and most classic SQL engines run queries this way. The
verbs in `qry.py` are Volcano operators written as generators.

## Others on the same road

    who                          what
    ---------------------------  -----------------------------------------
    SICP (1985), sections 3.5    streams as lazy lists; 4.4 builds a query
    and 4.4                      language on them
    Unix pipes                   grep | sort | uniq | head is where, sort,
                                 distinct, limit
    David Beazley, "Generator    this, in Python: pipelines of generators
    Tricks for Systems           over log files
    Programmers" (PyCon 2008)
    LINQ (C#, 2007)              Where, Select, GroupBy, Join, OrderBy as
                                 lazy iterators; nothing runs until you
                                 loop
    Java streams, Rust           the same deferred pipeline, once per
    iterators, Clojure lazy      language
    seqs, Spark RDDs
    petl (Python)                the closest library: lazy tables with
                                 select, join, sort, aggregate

The `And` and `Gt` tuples have relatives too. SQLAlchemy's `and_()` and
`or_()`, Django's `Q` objects and MongoDB's `{"$and": [...]}` all say the
same thing: the query is data, so it can be printed, stored and built by
a program.

## What the model cannot do

`sort` and `group` cannot stream. Each must read every row before it
can give its first one back. The literature calls them blocking
operators, or pipeline breakers. So `limit=3` reads three rows, unless a
`sort` or a `group` sits upstream; then everything is read first.

## Where the time goes

It is tempting to say "one function call per row, per operator, is
slow". Measured, that blames the wrong part.

Setting a query up costs nothing worth counting: a three verb query
takes 6 microseconds to build, once, however many rows follow. Handing
a row from one generator to the next is cheap too, about 12 nanoseconds.
What costs is `ev`, the little interpreter that walks the query's tuples
again for every row.

Nanoseconds per row, over 215,500 rows (the `item` table 100 times
over; Python 3.15, one laptop):

    ns per row  what
    ----------  ----------------------------------------------------
            26  a plain Python loop, with the test written as Python
            15  one generator that does nothing but pass rows on
            37  three of those, chained
           267  where=Gt(T.item.qty, 20)   the full name
           540  where=Gt(c.qty, 20)        the short name, found by
                                           scanning the row's keys
          1288  where=And(Gt(c.qty, 20), Lt(c.price, 30))

So the iterators are nearly free, and interpreting the expression costs
ten to fifty times a plain loop. Engines that care about speed fix
exactly this. Some compile the expression once into real code (HyPer,
2011). Others stop working a row at a time and process whole columns in
batches (MonetDB/X100, 2005), which is also why pandas beats this on big
tables.

`qry.py` does neither, on purpose. On a few thousand rows nobody waits,
and `ev` stays three lines.

## Against a query written by hand

The fair test is a whole query, not one verb. Here is demo 9 (three
tables, group, having, sort) the way a programmer in a hurry would write
it, with the plan worked out in their head:

    def hardJoins(T):
      cust = {r["cust.id"]: r["cust.name"] for r in T.cust}
      ords = {r["ord.id"]: cust[r["ord.cust"]] for r in T.ord}
      units, lines = {}, {}
      for r in T.item:
        k = ords[r["item.ord"]]
        units[k] = units.get(k, 0) + r["item.qty"]
        lines[k] = lines.get(k, 0) + 1
      return sorted(((k, n, lines[k]) for k, n in units.items()
                     if n > 3000), key=op.itemgetter(1), reverse=True)

and the same question, asked of `qry`:

    qry(T.item,
        join=[(T.ord,  Eq(T.item.ord, T.ord.id)),
              (T.cust, Eq(T.ord.cust, T.cust.id))],
        group=(T.cust.name, dict(units=Sum(c.qty), lines=Count(c.qty))),
        having=Gt(c.units, 3000),
        sort=Neg(c.units))

`python3 qry.py --speed` runs three such pairs, checks that each pair
returns the same rows, and times them (the best of 20 runs, in
microseconds, on one laptop):

    query                              by hand      qry   qry is
    ---------------------------------  -------  -------  -----------
    where  customers in Germany              3      145  52x slower
    group  customers per country             7      185  27x slower
    joins  3 tables, group, having         301     9292  31x slower

So `qry` is about 30 to 50 times slower than the same query written by
hand. Three things buy the hand-written speed, and none is the loop:

- **No interpreter.** `r["item.qty"]` is one dictionary lookup. `ev`
  walks a tuple, calls a function and, for a short name, scans the
  row's keys.
- **No merged rows.** The hand version keeps only what it needs (a
  name, two running totals). `qry` builds a whole merged row for every
  pair that joins: 2155 dictionaries of 30 keys each.
- **A plan.** The programmer saw that an order's customer name can be
  looked up once, before the big table is read. `qry` joins in the
  order it is told.

And yet the slowest answer above arrives in 9 milliseconds. What the
hand version costs is not time but everything else: ten lines against
six, a new function for every question, and nothing that can be
printed, stored, edited in a browser or written by another program.
That is the whole trade a query language makes.

## Lessons learned

There is a world of difference between a working high-level
specification language and an efficient query system. This experiment
measures that difference, and says what it is made of.

**The language is the small part.** Eight verbs, expressions, names that
know their table and a join fit in about 100 lines, and took an evening.
A specification language only has to say *what* is wanted, and be
right. `qry` does that: every pair in `--speed` returns the same rows.

**The system is the large part.** An efficient query system has to
decide *how*. Each of the three things the hand-written query did is a
whole subsystem in a real database:

    by hand                          in a database
    -------------------------------  ----------------------------------
    r["item.qty"], not ev            compiling expressions; working in
                                     batches of a column
    keep a name and two totals       carrying only the columns a query
                                     uses, and fetching the rest late
    look up the customer name once,  a planner: the order of joins,
    before reading the big table     filtering before joining, picking
                                     an index, from counts of the data

That is where the tens of thousands of lines go. `qry` has one of
these, in its smallest form: the index behind `Eq`. It has no planner
at all; it always joins before it filters, whatever the query says.

**The gap is 30 to 50 times, not thousands.** A naive language over an
honest data structure is slow by a constant, and on small tables that
constant buys nothing anyone can feel. The time to build the system is
when a real question is too slow, and not before.

**The language is what makes the system possible later.** A `qry`
query is data and says nothing about how to run it, so a planner could
reorder its joins or move its `where` and every existing query would
get faster without being touched. The hand-written version is already
as fast as it will ever be, and only its author can change it.

So: write the specification language first. It is cheap, it shows what
people actually ask, and it leaves the door open.

## What is unusual here

Not the idea: the size. Verbs, expressions, table-qualified names and an
indexed join fit in about 100 lines of code, with no dependencies, and a
query can be printed as the SQL it means. Most of the systems above are
tens of thousands of lines.

## Appendix: SQL, stretched to cover learning

`qry` asks the questions SQL asks: which rows match, in what order,
grouped how. A learner asks different ones: which rows are *like* this
one, which are *best*, which few are worth the cost of a label. People
have been stretching SQL to ask those since 1996. This appendix lists
the papers, then tests a small language against them.

The small language is EZQL, from the pamphlet in `~/gh/wishable`
(chapter 9), cut down to what the learners in `~/gh/enuf` need. Those
learners never match rows. Every time they pick rows, they sort by a
score and keep the top few. So the language has one select:

    rows   :=  table
            |  rows TOP k BY score [PER class]    the only select
            |  LABEL rows                         the only verb that costs
    score  :=  RANDOM | NEAR row [USING cols] | GOAL | model
    model  :=  RANGES OF rows BY GOAL TOP k       the only learner
    fold   :=  MEAN | MODE | MEDIAN | BINS
    diff   :=  SAME xs ys
    meta   :=  n TIMES query                      then fold the n answers

`qry` already holds the seed of it: `sort=` then `limit=` is
`TOP k BY`. What `qry` lacks is the scores.

### The papers

**SQL plus learning, head on**

    Imielinski and Mannila. "A database perspective on knowledge
    discovery". Communications of the ACM, 1996.
        The idea itself: "inductive databases", where a model is the
        answer to a query.

    Han, Fu, Wang, Koperski and Zaiane. "DMQL: a data mining query
    language for relational databases". SIGMOD workshop on data
    mining and knowledge discovery, 1996.
        A whole mining language, written in the style of SQL.

    Meo, Psaila and Ceri. "A new SQL-like operator for mining
    association rules". VLDB, 1996.
        One new operator, MINE RULE.

    Netz, Chaudhuri, Fayyad and Bernhardt. "Integrating data mining
    with SQL databases: OLE DB for data mining". ICDE, 2001.
        CREATE MINING MODEL and PREDICTION JOIN. Became Microsoft's DMX.

    Hellerstein and others. "The MADlib analytics library, or MAD
    skills, the SQL". VLDB, 2012.
        Learners written as SQL aggregates, run inside the database.

    Feng, Kumar, Recht and Re. "Towards a unified architecture for
    in-RDBMS analytics" (Bismarck). SIGMOD, 2012.
        One aggregate that fits many kinds of model.

    Mansinghka, Tibbetts, Baxter, Shafto and Eaves. "BayesDB: a
    probabilistic programming system for querying the probable
    implications of data". arXiv:1512.05006, 2015.
        INFER, SIMULATE and ESTIMATE. The closest in spirit to EZQL.

**Ranking as a first-class operator** (the claim behind `TOP k BY`)

    Li, Chang, Ilyas and Song. "RankSQL: query algebra and
    optimization for relational top-k queries". SIGMOD, 2005.
        Puts ranking in the algebra, beside select and join. This is
        the "one select" claim, already argued.

    Fagin, Lotem and Naor. "Optimal aggregation algorithms for
    middleware". PODS, 2001.
        How to find the top k without scoring every row.

    Ilyas, Beskales and Soliman. "A survey of top-k query processing
    techniques in relational database systems". ACM Computing
    Surveys, 2008.
        The map of that field.

**Many goals at once** (`GOAL`)

    Borzsonyi, Kossmann and Stocker. "The skyline operator". ICDE,
    2001.
        SKYLINE OF price MIN, mpg MAX: the rows no other row beats.

    Kiessling and Kostler. "Preference SQL: design, implementation,
    experiences". VLDB, 2002.
        PREFERRING: soft wants, in place of hard filters.

**A verb that costs, because it asks a person** (`LABEL`)

    Franklin, Kossmann, Kraska, Ramesh and Xin. "CrowdDB: answering
    queries with crowdsourcing". SIGMOD, 2011.
        SQL where people fill in some of the cells, and the cost of
        asking them is part of the plan.

**The landscape**

    Kumar, Boehm and Yang. "Data management in machine learning:
    challenges, techniques, and systems". SIGMOD tutorial, 2017.

A caution on these citations. Six were checked against a web search on
2026-12-24: RankSQL, BayesDB, Fagin, the skyline operator, Preference
SQL and the SIGMOD tutorial. The rest are from memory. Check each one
before citing it.

### Do those papers need words this language lacks?

    their keyword                    here                 verdict
    -------------------------------  -------------------  ----------------
    ORDER BY .. LIMIT k, as one      TOP k BY score       have it
    operator (RankSQL)
    PREFERRING (Preference SQL)      BY GOAL, BY model    have it
    TABLESAMPLE                      BY RANDOM            have it
    NTILE                            BINS                 have it
    crowd columns (CrowdDB)          LABEL                have it
    INFER (BayesDB)                  NEAR, then a fold    have it
    CREATE MODEL, PREDICTION JOIN    none                 left out, on
                                                          purpose
    SKYLINE                          none                 not needed
    MINE RULE                        none                 not needed
    SIMULATE (BayesDB)               none                 not needed

Why the last four are missing:

- **`CREATE MODEL`, `PREDICTION JOIN`.** These treat a model as an
  object that sits beside the query language. Here a learner is itself
  a few queries, so there is no such object to create.
- **`SKYLINE`.** `enuf` never asks whether one row beats another on
  every goal. It folds all the goals into one distance to the ideal.
- **`MINE RULE`.** `enuf` scores ranges one at a time. It never joins
  two of them with `AND`.
- **`SIMULATE`.** `enuf` never invents rows.

So the papers add no word that `enuf` needs. The gap runs the other
way: EZQL, as the pamphlet has it, is three words short of `enuf`.

    GOAL        distance to the ideal; the pamphlet says it does not
                run yet
    TIMES       30 voters in a forest; 20 repeats of a test
    PER class   a sample with the same number of rows from each class

Where pressure to grow will come from later, none of it from `enuf`:
a reader who wants Pareto fronts will ask for `SKYLINE`; rules that
join two ranges will need more than `RANGES OF`; and rows that arrive
one at a time have no word yet.

### Where this differs from most of the above

Nearly every paper in the first group bolts a model onto SQL: create
it, then predict with it. The model stays a black box beside the
language. The position here is the opposite one: no model object, and
the learner written out as queries. Of the papers listed, only RankSQL
and BayesDB lean that way.

None of this small language is built in `qry.py`. It is a reading of
`enuf`'s code, set down as a grammar.
