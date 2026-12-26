# src

One directory per lesson. A lesson that is a duel (two methods, the
same task, seed after seed; then a verdict: are they the same?) holds
the same three files:

    file        what it is
    ----------  --------------------------------------------------------
    core.py     the lesson's own logic and its default settings; no
                screen, no named methods; `--all` runs its checks
    plugins.py  the named methods, as dicts of functions (to add one,
                write the function and add it to its dict); the task
                the duel runs; the command line
    tui.py      the lesson's view of one run, for the duel's screen

    cd sort                        # or cache, stats, active
    python3 core.py --all          # check the logic
    python3 plugins.py -h          # every command and setting
    python3 plugins.py --compare   # every method, many seeds
    python3 plugins.py --grid      # every method, on every kind of task
    python3 plugins.py --duel      # -how against -vs
    python3 plugins.py --tui       # the duel, as a screen (or: tui.py)

The screen is the same for every duel. Right: method A, over method B.
Left: the lesson's own choices and, under them, its settings (Config).
Middle: the run now, as the lesson draws it; under it, each side's
runs, their mean, and the verdict.

    key         what it does
    ----------  --------------------------------------------------------
    tab         focus: A, B, the lesson's lists, then Config
    up, down    pick from the list in focus; the duel restarts
    left,right  the last, next folder (names like config/SS-A show as
                folders; only the one in use is open)
    enter       in Config: type a new value for a setting, then enter
    space       run, or pause, a round (-repeats seeds); it stops at
                the round's end, with the last run still on show
    g           go to the round's end, at once
    + -         4 times faster, slower
    r, s, S     the same duel again; the next, the last seed
    q           quit

`-repeats 1` stops after every run, to study it. The data for active
is ../etc/data: 58 csv files, in folders (`-data config/SS-A`); all
but two are small files from MOOT's optimize collection.

    dir      what it is (simplest first)
    -------  -----------------------------------------------------------
    rps      rock, paper, scissors: strategies as small files; matches,
             leagues, and a screen to play against one
    sort     sorting as a race: a duel between two sorters, counted in
             compares, with the list drawn as bars
    cache    a few slots in front of something slow: a duel between
             two policies for which item gives way, counted in misses
    stats    when are two samples the same? the tests (core.py); a
             duel between two of them, over pairs of distributions
             drawn as histograms
    learn    learners that answer wishes: guess the commonest class
             (major.py), then naive Bayes and its scorecard (nb.py)
    active   active learning: label few rows, find a good one; a duel
             between two strategies for picking the next row to label
    qry      a tiny SQL over rows, built from generators; a browser for
             its demo queries; the same again in Lua
    coc      models made of nudges: drivers that push a goal up or
             down, with unsure slopes, so every answer is many runs
             (core.py); three such models (plugins.py): COCOMO effort,
             defects and risk; and invented ones for agile teams, and
             for software built with AI help; a duel between ways to
             change a project: a search that pins its drivers one by
             one, or one of the model's named changes; and a screen
             (`--hand`) to change a project yourself

The duels are sort, cache, stats, active and coc. The others (rps,
learn, qry) are older: each has its own file names, a logic file (run
it with `-h`) and a screen (`--tui`).

Not built yet (simplest first). The first group are duels: each would
be one more directory of core.py, plugins.py and tui.py. One run a
student can follow, twenty runs, one number, a verdict.

    screen     what it would show                       the lesson
    ---------  ---------------------------------------  -----------------
    poll       ask n people out of a crowd; the error   error shrinks as
               of the guess                             1 / sqrt(n)
    hire       skip k candidates, then take the next    the 37% rule
               best; how often the best is hired
    hash       insert n keys; probes per key as the     load factor
               table fills
    queue      one day at one checkout; the mean wait   waits explode
                                                        near 100% load
    balance    send n jobs to n servers; the longest    the power of two
               queue                                    choices
    bandit     100 pulls on k slot machines; the        explore vs exploit
               reward lost

The second group are demos 3 to 10 of ../plan.md, which says more
about each.

    screen     what it would show                       the lesson
    ---------  ---------------------------------------  -----------------
    bloom      add words, bits light up; ask "seen it?" approximate, on a
               and get no, or maybe                     budget
    fsm        press events; the current state lights   data over code
               up in a table
    calc       type an expression; its tree redraws as  code shape follows
               you type                                 data shape
    search     change the temperature; watch a walker   mechanism apart
               on a landscape                           from policy
    replay     scrub time back and forth over a log of  single source of
               key presses; branch from any moment      truth
    sheet      edit a cell; only the cells that depend  single source of
               on it flash                              truth
    git        commit, browse the commits, check one    immutability
               out
    sudoku     fill a cell; the other cells' candidates say what, not how
               shrink

Shared by the lessons:

    file       what it is
    ---------  ---------------------------------------------------------
    lib.py     csv reader, command line, `mean`
    data.py    the simplest data model: Num, Sym, tables, distances
    duel.py    what every duel shares: the task, the duel, the verdict
               (by `same`, from stats/core.py), the command line
    screen.py  what every screen needs (clipped text, colours, boxes,
               the draw / read-a-key loop); and the duel's screen
    Makefile   every lesson's Makefile is one line: `include ../Makefile`

Not lessons:

    file        what it is
    ----------  --------------------------------------------------------
    robots.py   a game on its own: BSD robots
    attic/guru  what the lessons replaced: the course's first tools
                (Balsa trees and active learning, behind a batch
                command line and a Textual screen). The notes in
                ../docs/lect still use them.
