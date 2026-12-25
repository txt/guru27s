# Software Gurus: ten demos

A plan, written 2026-12-24. Demos 1 and 2 are built, in `src/`. Demos 3
to 10 are proposals: nothing below about them has been built or measured
yet.

## What every demo must have

Four things. A demo that lacks one is cut, or folded into another.

    1. core theory     an idea with a name, a paper and a date
    2. a principle     a lesson about software that outlives the demo
    3. a simple start  a first version of 10 to 30 lines that works
    4. a toy to play   a small screen where changing something shows
                       the idea; the screen only draws and reads keys

## The ten at a glance

     #  demo                       principle                       built
    --  -------------------------  ------------------------------  -----
     1  rock, paper, scissors      model apart from dialogue       yes
     2  qry, a query language      say what, not how               yes
     3  spreadsheet that is make   single source of truth          no
     4  event log                  single source of truth          no
     5  state machine              data over code                  no
     6  parser and calculator      code shape follows data shape   no
     7  git                        immutability                    no
     8  Bloom filter               approximate, on a budget        no
     9  local search               mechanism apart from policy     no
    10  Sudoku                     say what, not how               no

## The demos

### 1. Rock, paper, scissors

    theory     the task-artifact cycle (Carroll and Rosson); Lehman's
               laws; the ladder of abstraction (Bret Victor); emergence:
               who wins a league is written in no single strategy
    principle  keep the model apart from the dialogue: anything the
               screen can do, the command line can do in batch
    start      one game: a throw, a throw, a winner
    play       pick two strategies, watch a match; edit a strategy and
               it reloads
    surprise   each rung of the ladder asks a question the rung below
               could not
    status     built: src/rps (rps.py, rpsui.py, theory.md)

### 2. qry, a query language made of generators

    theory     relational algebra; the Volcano iterator model (Graefe
               1994); optimizing by rewriting the query (projection
               and predicate pushdown)
    principle  say what, not how; make it right, measure, then make it
               fast; keep the slow version as the judge
    start      where, as a generator of three lines
    play       pick a canned query, see its rows; enter edits it in
               nano and reruns it
    surprise   generators are nearly free; the interpreter is the cost.
               qry is 30 to 50 times slower than code written by hand,
               and four textbook tricks win back 3.2 times
    status     built: src/qry (qry.py, qrytui.py, theory.md,
               tricks.py, tricks.md)

### 3. A spreadsheet that is also make

    theory     dependency graphs; topological sort; "Build systems a
               la carte" (Mokhov, Mitchell, Peyton Jones 2018)
    principle  single source of truth: a derived value is never
               stored, only recomputed from its sources
    start      three cells; recompute everything on every change
    play       edit a cell; only the cells that depend on it flash
    surprise   a spreadsheet, make and a screen that redraws itself
               are one program
    status     not built

### 4. Event log: undo, replay, time travel

    theory     a deterministic state machine; state as a fold over
               events; event sourcing
    principle  single source of truth: the log is the truth and the
               state is derived; so runs can be reproduced
    start      replay a list of key presses, given a seed
    play       scrub time back and forth; branch from any moment
    surprise   every bug report becomes a seed and a list of keys
    status     not built; src/robots.py (a game with pluggable robot
               players) is its natural home

### 5. A state machine, driven by a table

    theory     finite state machines; statecharts (Harel 1987);
               regular expressions compile to them (Thompson 1968)
    principle  data over code: put the logic in a table, and an
               illegal state cannot even be written down
    start      a dict of (state, event) to next state
    play       press events; the current state lights up in the table
    surprise   second half: a pattern such as a?a?a?aaa takes seconds
               to match by backtracking, and microseconds as a machine
    status     not built

### 6. A parser and a calculator

    theory     context-free grammars; recursive descent
    principle  the shape of the code follows the shape of the data
               (Jackson): one function per grammar rule
    start      sums only: 1 + 2 + 3
    play       type an expression; its tree redraws as you type
    surprise   adding a level of precedence is adding one function
    status     not built; it would also give qry a real syntax

### 7. Git in 100 lines

    theory     content addressing; Merkle trees
    principle  immutability: nothing is changed, only added; a thing's
               name is the hash of its content
    start      store some bytes, get back their hash
    play       commit, browse the list of commits, check one out
    surprise   a commit is a hash of hashes; a branch is a tiny file
               holding one hash
    status     not built; keep the screen a plain list, not a drawn
               graph

### 8. A Bloom filter

    theory     hashing; probability; the false positive rate is
               (1 - e^(-kn/m))^k for k hashes, n items, m bits
    principle  approximate on purpose, with an error budget chosen in
               advance
    start      a set of hashes
    play       add words; bits light up; ask "seen it?" and get no, or
               maybe
    surprise   the formula predicts the measured error rate
    status     not built

### 9. Local search

    theory     optimization landscapes; hill climbing; simulated
               annealing (Kirkpatrick 1983)
    principle  mechanism apart from policy: one search loop, and the
               rule for accepting a move is swapped in; good enough,
               and measured
    start      hill climbing on one number
    play       change the temperature; watch the walker on the
               landscape
    surprise   accepting worse moves finds better answers
    status     not built

### 10. Sudoku

    theory     constraint satisfaction; propagation, then search
               (Norvig, "Solving every Sudoku puzzle")
    principle  say what, not how: state the rules and let an engine
               find the answer; prune before you search
    start      brute force: try every digit in every cell
    play       fill a cell; the candidates of the other cells shrink
    surprise   propagation alone solves the easy puzzles; no search
    status     not built

## Two practices, applied to every demo

These were first listed as demos. They failed the fourth test (nothing
to play with), and they work better as habits:

- **Keep an oracle.** Every demo keeps its simple first version, and a
  test checks that the clever version gives the same answers. In `qry`
  this is `tricks.py --same`.
- **An agent can drive it.** Every demo can be run, and understood,
  from its `--help` alone, with no screen.

## How they chain

    2 -> 6 -> 5    a language as data; then its syntax; then a pattern
                   compiled into a machine
    3, 4, 7        three answers to "what changed, and can I get back?"
    2, 10          two engines that are told what, and work out how
    8, 9           two trade-offs, each measured against its theory
    1 -> all       every demo is a model first and a screen second

## Which principle, where

    model apart from dialogue      1, and every screen after it
    say what, not how              2, 10
    single source of truth         3, 4
    data over code                 5, 6
    immutability                   7
    measured trade-offs            2, 8, 9
    mechanism apart from policy    9, and src/robots.py

## Gaps

Two core principles have no demo, because neither gives anything to
play with:

- information hiding (Parnas 1972, the KWIC index)
- design by contract (Meyer; Hoare logic)

## Already built, and not in the ten

- `src/robots.py`: a curses game whose robot players plug in.
- `src/learn/nb.py`, `nbtui.py`: a classifier that explains itself with
  a scorecard, and a screen over it.

Either could replace a weaker demo, or make the list twelve.

## Cut, and why

    Lisp in 90 lines     repeats the lesson of qry; its screen is only a
                         prompt
    task scheduler       no clear principle; you watch, you do not play
    regex, on its own    folded into 5
