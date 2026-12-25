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

So the iterators are nearly free, and interpreting the expression is
ten to fifty times a plain loop. Engines that care about speed fix
exactly this. Some compile the expression once into real code (HyPer,
2011). Others stop working a row at a time and process whole columns in
batches (MonetDB/X100, 2005), which is also why pandas beats this on big
tables.

`qry.py` does neither, on purpose. On a few thousand rows nobody waits,
and `ev` stays three lines.

## What is unusual here

Not the idea: the size. Verbs, expressions, table-qualified names and an
indexed join fit in about 100 lines of code, with no dependencies, and a
query can be printed as the SQL it means. Most of the systems above are
tens of thousands of lines.
