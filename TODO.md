basic assigned: pull t to pull it apart. sufy some cut dw version f weka and implementat that. all internal gui stuff available in batch

basic python

hod

type systems

basic ai
- the mneu example
- simulated annleaing
- tree (learned from examples annlealled?)
- restart, retry 

config:
- the windows registraty stoey
- Nixos
- the py.Makefile story

CI
- the html auto generated story
- my fixes in py/Maefile

## nb.py / nbtui.py: which tasks does the screen support?

Checked against src/learn/nbtui.py on 2026-12-20. [x] = supported,
[~] = partly, [ ] = not yet. "view N" is a tab in the screen.

### The ladder of methods (each rung reuses the one below)

- [~] 0 see the data. View 5 shows class counts and one column's
      counts per class. No browsing of raw rows; no all-columns summary.
- [x] 1 classify. The verdict panel.
- [x] 2 confidence, abstain. `TOO CLOSE TO CALL` (setting `close`).
- [x] 3 classify with unknowns, what-if. `?`, left/right, enter, `N`.
- [~] 4 ask next. Only the single best unknown column is marked `ask`.
      The service `ask` returns the full ranking; no view shows it.
- [x] 5 anomaly. "fits better than N% of rows", `STRANGE ROW`.
- [x] 6 explain one row: why, why not. View 1; `c` picks the class.
- [~] 7 explain the model. View 2 shows one column at a time. The whole
      card is only in `nb.py -card`.
- [x] 8 check the explanation. View 6 (trust): doubts for this row,
      then every caveat.
- [x] 9 counterfactual, one row. View 3; `x` locks cells; `a` applies.
- [x] 10 counterfactual, all rows (a plan). View 4.
- [x] testing. `t` one row, space auto, `T` all; running tally.

Not on the screen at all:
- [ ] suspect labels: train rows the model strongly disagrees with.
- [ ] how much data is enough: accuracy after 10, 20, 40... rows.
- [ ] which classes get confused (a confusion table after `T`).
- [ ] mark columns as not changeable in the data (now: `x` by hand).
- [ ] word changes as correlation ("rows like this tend to..."),
      not as advice.

### Abduction: T u A |- G, and T u A |/- false

Recalled from "Applications of Abduction: Knowledge-Level Modeling"
(1996) and HT4; check the task list against the paper.
T = the class tables. IN = the row's known cells. A = values assumed
for unknown or changed cells. G = the class wanted.

- [x] rule 1, reach the goal: `flip(...).ok`, shown in view 3.
- [~] rule 2, no contradiction: view 3 shows how many real rows have
      the assumed values (`few`) and any caveat. Graded, not logical:
      "too rare to trust", never "impossible".
- [~] worlds and BEST: one answer only, by fewest changes. No way to
      see rival sets of assumptions or to pick another BEST.

Tasks:
- [x] prediction (of the class). Not of other unknown cells.
- [x] classification.
- [~] explanation. Why and why-not exist. No model of what the reader
      already knows, so BEST cannot prefer familiar ideas.
- [ ] tutoring.
- [~] planning. View 4 finds changes that flip rows. No cost per
      action, no ordering of steps.
- [ ] monitoring: re-check a chosen plan as new facts arrive.
- [~] diagnosis, set-covering. View 1 lists the cells behind a
      verdict; it does not find the fewest that explain it.
- [~] diagnosis, consistency-based. View 3 is close: the fewest
      changes that restore the wanted class.
- [x] validation. `t`/`T` on held-out rows; `nb.py -xval`, `-marks`.
- [~] verification. The audit finds where card and rows disagree.
      Nothing reports columns or ranges that never matter.
- [ ] case-based reasoning: show the stored rows most like this one.

## screens to build next

- [x] sorting: a screen like src/active's duel, to test different
      sorting strategies against each other. Now in src/sort.
