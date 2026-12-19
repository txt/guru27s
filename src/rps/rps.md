# RPS(1)

## NAME

**rps.py** - rock, paper, scissors: play, simulate, compare strategies

## SYNOPSIS

```
python3 rps.py [-SETTING VALUE | -FLAG | -COMMAND] ...
python3 rps.py -h
```

## DESCRIPTION

**rps.py** plays rock, paper, scissors. You play against a strategy, or two
strategies play each other: one match, or a league of everyone against
everyone. **-tui** shows a match on a full-screen arena.

A *strategy* is a small Python file in **strategies/**. It looks at the
moves so far and returns its next move. Saved edits reload live, even in
the middle of a running match.

Every run is repeatable. The same *seed* and the same strategies give the
same match, in batch and in the TUI. Anything the TUI shows or does, the
command line can do too.

The command line is a list of words, run left to right:

- **-***setting* *value* sets a setting, e.g. **-games 50**.
- **-***flag* flips a true/false setting, e.g. **-each**.
- **-***command* runs a command, using the settings as they are so far.

So settings go before the commands that use them, and one line can run
several commands: **-games 50 -match -games 500 -match**. **--** works as
well as **-**. With no words at all, **rps.py** prints its help.

## INSTALL

Needs Python 3.8 or newer. There is nothing to install: **rps.py** uses
only the standard library.

```
git clone https://github.com/txt/guru27s
cd guru27s/src/rps
python3 rps.py -list
```

**-tui** needs **curses**, which macOS and Linux include. On Windows, run
it under WSL. Every other command works anywhere Python runs.

## COMMANDS

**-play**
: You against strategy **b**. Type **r**, **p** or **s**, then Enter, to
  throw. **q**, ctrl-c or ctrl-d quits and prints the final score.

**-match**
: Strategy **a** (the left hand) against **b** (the right hand) for
  **games** games, with no screen. Then prints the report the TUI's stats
  pane shows: the leader, wins, losses and draws, the recent results, a's
  lead over time, the moves each one threw, and each strategy's
  description (or **BROKEN** and its error). Uses **-each**, **-hands**
  and **-json**.

**-league**
: Every strategy against every other, **games** games each. Prints a
  table of the net win % (wins minus losses) of each row against each
  column, sorted by each row's average. Uses **-json**.

**-list**
: Every strategy and its description. A strategy that fails to load, or
  returns a bad move, shows as **BROKEN** with its error.

**-tui**
: The full-screen arena, **a** against **b**. See **TUI KEYS**.

**-edit**
: Opens **strategies/***name***.py** in **$VISUAL**, else **$EDITOR**,
  else **vi**. A new name starts from a template. Saved changes reload
  live, even in a running TUI.

**-h**
: Lists every command and every setting, with its current value.

## SETTINGS

**-a** *NAME*
: The left hand, for **-match** and **-tui**. Default: **human**.

**-b** *NAME*
: The right hand, for **-match** and **-tui**, and your opponent in
  **-play**. Default: **rand**.

**-games** *N*
: Games per match, for **-match** and **-league**. Default: **1000**.

**-seed** *SEED*
: An integer, or **random** for a fresh seed. A random seed is printed
  to stderr, so the run can be replayed. Default: **1**.

**-name** *NAME*
: The strategy for **-edit**. Default: **mine**.

**-each**
: (flag) **-match** prints one line per game: its number, both moves, the
  winner.

**-hands**
: (flag) **-match** draws both hands for every game.

**-json**
: (flag) **-match** and **-league** print JSON, for other programs.

**a** and **b** must be strategy names, as **-list** shows them. Anything
else stops with an error that lists the valid names.

## TUI KEYS

```
left/right, h/l, tab   pick a hand (A or B)
up/down, k/j           change that hand's strategy
space                  run / pause
n                      one game
+ / -                  faster / slower
r                      reset the match (replays from the seed)
s                      set the seed
S                      a new random seed
e                      edit that hand's strategy in $EDITOR
q                      quit
```

The menu bar at the bottom lists them too.

## STRATEGIES

Each **strategies/***NAME***.py** is a player. It must define:

```python
"""One line: what this strategy does (shown by list and the TUI)."""
def play(me, them):
  # me, them: lists of the moves so far, oldest first
  return "rock"            # or "paper" / "scissors"
```

The docstring's first line is the strategy's description. A file whose
name starts with **_** is ignored. A strategy that crashes, or returns
anything else, plays randomly and is marked **BROKEN**.

The ones supplied:

```
anti_wsls    Assume they play win-stay, lose-shift; beat what that predicts.
beat_last    Play what beats their last move.
copycat      Play whatever they played last.
cycle        rock -> paper -> scissors -> rock ...
frequency    Beat their most common move so far.
human        Typical human: opens rock, win-stay/lose-shift, no 3 in a row, 20% noise.
rand         Uniform random: unbeatable, and unable to exploit anyone.
rock         Always rock. Novices open with it most.
wsls         Win-stay, lose-shift: how people play (Zhejiang, 2014). After a win,
```

## EXAMPLES

Play against the typical human:

```
python3 rps.py -b human -play
```

Watch five games, one line each:

```
$ python3 rps.py -a human -b rock -games 5 -each -match
     1  rock     rock      draw
     2  paper    rock      human
     3  paper    rock      human
     4  scissors rock      rock
     5  rock     rock      draw
human vs rock   5 games   seed 1
LEADER  human ahead by 20.0% (wins - losses)
...
```

See how badly win-stay, lose-shift loses to a strategy that expects it:

```
$ python3 rps.py -a anti_wsls -b human -match
anti_wsls vs human   1000 games   seed 1
LEADER  anti_wsls ahead by 75.8% (wins - losses)
  anti_wsls          819  81.9%
  human               61   6.1%
  draws              120  12.0%
...
```

Rank every strategy, with a fresh seed:

```
python3 rps.py -seed random -league
```

Save one match's stats for another program:

```
python3 rps.py -a wsls -b rock -games 100 -json -match > wsls-rock.json
```

Two match lengths in one run:

```
python3 rps.py -a wsls -b rock -games 10 -match -games 1000 -match
```

Write a new strategy, then pit it against the others:

```
python3 rps.py -name mine -edit
python3 rps.py -league
```

Watch two strategies in the arena:

```
python3 rps.py -a human -b anti_wsls -tui
```

## FILES

**rps.py**
: The model (rules, strategies, matches, stats), the ASCII art, and the
  commands (its **eg_** functions) and settings (**the**).

**cli.py**
: The command line: turns **-x** into **eg_x()** and **-key value** into
  **the.key = value**.

**rpsui.py**
: The full-screen arena, loaded only by **-tui**. **python3 rpsui.py -a A
  -b B** runs it directly.

**strategies/**
: One file per strategy. **strategies/_README.md** describes the format.

## EXIT STATUS

**0** on success. **1** for an unknown word on the command line, or an
unknown strategy name.

## ENVIRONMENT

**VISUAL**, **EDITOR**
: The editor for **-edit** and the TUI's **e** key. Default: **vi**.
