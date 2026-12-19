# Why rps.py looks like this

Ask a student to write rock, paper, scissors, and most write one game:
a prompt, a throw, a winner. The rules, the computer's move and the
keyboard are all tangled in one loop. It works, and it can never become
anything more.

`rps.py` is the same game a few steps further on. Each step came from
using the step before, and each one asks a question the last one could
not.

## Two ideas with names

**The task-artifact cycle** (Carroll and Rosson, HCI). Tasks create the
need for an artifact. Using the artifact changes the tasks, which creates
the need for new artifacts, and so on, forever. Once you can play one
game, you want to know who wins over a thousand. Once you know that, you
want to know which strategy is best. Using the thing changes what you
expect from the thing.

Software engineering has the same idea as Lehman's *E-type* programs. A
program used in the world changes that world, so its requirements keep
changing ("continuing change", the first of Lehman's laws).

**The ladder of abstraction** (Bret Victor). Start with one concrete
case, then abstract over time, then over the parameters. Each rung
treats the rung below as data to look across.

## The ladder in rps.py

| rung | question | rps.py |
|---|---|---|
| 1. one game | can I play it? | `rps.py -play` |
| 2. over time | who wins over many games? | `rps.py -a A -b B -match` (stats, lead, moves thrown) |
| 3. over strategies | which strategy is best, and against whom? | `rps.py -league` |
| 4. a playground | what if I change a strategy? | `strategies/*.py`, `rps.py -edit`, live reload, seeds for replay, `rps.py -tui` |
| 5. over people | what do real players do, and how do I beat that? | not yet |

Rung 5 is where the cycle goes next. Watch real people play, learn their
habits, and turn those habits into strategies. Then rungs 2 to 4 apply to
them as well.

## What keeps the ladder open

Separating the model from the dialogue. Rung 2 needs a thousand games,
and nobody presses a key a thousand times. So the rules and the
strategies must run without a screen, and the screen must only draw what
the model computes.

`rps.py`'s rule: **anything the TUI can show or do, the command line can
do in batch.** The `Arena` class holds the match and computes the stats.
`rpsui.py` only draws them, and `rps.py -match` prints the same stats as
text.

A program written as one loop of input and output stops at rung 1. Each
rung above it needs a model it can run, repeat and compare.

## More ladders, from data mining

The same climb happens in data mining. In each ladder below, using one
rung raises the question (in italics) that the next rung answers.

**eg1: rock, paper, scissors.** The ladder above.

**eg2: classification to explanation.** Classification → *what does
the model not know?* → missing knowledge → *which new cases fall
outside it?* → anomaly detection → *fix what it gets wrong* → repair →
*what should we change?* → planning → *why?* → explanation.

**eg3: summaries to tuning.** The mean and sd of a column → *it must
work on streams* → incremental stats (Welford) → *are two runs
different?* → effect size and significance tests (Cliff's delta, KS) →
*with 20 treatments, which are the same?* → ranking (Scott-Knott) →
*which settings put me in the top rank?* → tuning → *each run is
costly* → tuning on a budget (the fewest evaluations).

**eg4: clustering to transfer.** Cluster the rows → *nearest-neighbour
search is slow* → clusters as an index → *the centroids stand in for
the data* → prototypes (data reduction, private sharing) → *what
separates two clusters?* → contrasts between clusters → *how do I move
from a bad cluster to a good one?* → plans → *my data is thin, but
another project's isn't* → transfer, using other projects' prototypes.

**eg5: optimisation to monitoring.** Sort rows by their goals
(domination, distance to heaven) → *labelling every row is costly* →
active learning, labelling only a few → *which to label next?* → a
surrogate model chooses → *why are the best ones best?* → rules for
best vs rest → *what should I change?* → plans → *does the plan still
hold next month?* → drift detection, and knowing when to relearn.

**eg6: discretisation to fairness.** Bin a column → *which bins
matter?* → rank the ranges by best vs rest → *combine the top ranges* →
contrast rules → *the rules are too long to read* → minimal rules, i.e.
explanation → *act on them* → treatments → *do they treat groups
differently?* → fairness: which ranges drive outcomes for protected
attributes, and repairing that.

**eg7: search to stopping.** Keyword search over papers → *too many
hits* → relevance labels → *labelling is slow* → active learning ranks
what to read next (as in FASTREAD-style literature reviews) → *when can
I stop?* → stopping rules with an estimated recall → *why was this paper
relevant?* → explanation → *the next review is similar* → transfer to
the next review.

**eg8: defect prediction to actionable analytics.** Predict buggy files
→ *inspection time is the real cost* → effort-aware prediction (the
fewest lines read) → *a new project has no history* → transfer from
other projects → *will managers believe it?* → explanation → *what
should we change?* → planning (which code metrics to move) → *is this
file unlike the training data?* → anomaly detection, to know when to
trust the model.

Across them all, the climb has the same shape: a predictor → doing it
cheaply (a budget, a stream, an index) → comparing → contrasting →
explaining → planning → knowing when to trust it.

## Read more

- J. M. Carroll and M. B. Rosson, "Getting around the task-artifact
  cycle: how to make claims and design by scenario", *ACM Transactions
  on Information Systems* 10(2), 1992.
- M. M. Lehman, "Programs, life cycles, and laws of software
  evolution", *Proceedings of the IEEE* 68(9), 1980.
- B. Victor, "Up and Down the Ladder of Abstraction", 2011.
  <http://worrydream.com/LadderOfAbstraction/>
