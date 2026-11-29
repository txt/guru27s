# Data mining with Balsa

[Course home](../../README.md) · [Starter](../../starter/README.md) · [Project](project.md)

## Three questions, one table

Rows are examples. Input columns describe each example; targets are values
we want to predict or improve. Classification predicts a category, regression
predicts a number, and optimization selects a row with desirable objectives.
In the starter format, `decision!` is a symbolic class, uppercase names start
numeric columns, `+` means maximize, `-` means minimize, and `X` marks an
ignored column. Open the three small [starter datasets](../../starter/data)
and identify the inputs and objectives before running anything.

Start with a baseline. For regression, predict the training mean each time.
Report mean absolute error (MAE) in target units. For classification, AUC
asks how reliably a positive case gets a higher score than a negative one,
with half credit for a tie. Chance is 50 on the course's 0–100 AUC scale.
Balsa aggregates one-versus-rest AUC for multiclass data. A baseline answers
whether the extra work bought anything.

## Trees and ensembles

A tree chooses a column and split by asking how much less mixed its targets
become. For classification, mixing is measured with entropy. For regression,
the starter uses spread around a mean. It works on binned inputs. Each leaf
holds a target summary used for prediction. Trace one row down two branches
in [Balsa](../../starter/balsa.py), then explain where its output came from.

An ensemble combines predictions across trees. Balsa samples rows per tree
and, for classification, samples candidate features at each split. Votes or
means can be more stable than the result from one tree, at a cost in work.

```sh
python3 starter/guru.py --config starter/config/classify.json --trees 1
python3 starter/guru.py --config starter/config/classify.json --trees 30
python3 starter/guru.py --config starter/config/regress.json --trees 1
python3 starter/guru.py --config starter/config/regress.json --trees 30
```

The easy fixture can saturate AUC. Use a MOOT dataset or several seeds before
drawing conclusions. Hold the split constant when comparing two methods.
Fit preprocessing on training rows and apply it to test rows. Do not pick
features, bins, or settings using held-out labels. Show the number of runs
and the spread of scores as well as the mean.

## Active learning

Suppose a configuration's latency and throughput take a long time to
measure. You have candidate rows and can see their settings. Their objective
values are available to the simulator, but a decision policy should see a
row's value only when acquiring or checking it. In [active.py](../../starter/active.py)
the default budget of 50 pays for four random warm starts, 41 more training
labels, and five final checks. Smart acquisition uses the best/rest
boundary to choose training rows. Random acquisition supplies a comparison
at the same budget. The ranker orders the held-out rows, then the evaluator
checks the top five and scores the best.

The starter reports a win score whose reference mean is 0 and whose best
training reference is 100. A held-out result can beat that reference or fall
below the mean. The natural comparison here is change in win score at the
same label budget. Also report elapsed time and identify what your method
had to know to choose a row.

Copy the optimization config and change `acquisition` from `smart` to
`random`, keeping the seed, ranker, and budget fixed. Predict when smart
acquisition should help. Try enough seeds to see what varies. Explain a run
where your prediction was wrong.

## Prac 1: Port and compare

Run `lua starter/shuffle.lua 42 10`. Port that small Park–Miller shuffle
from Lua to Python. Preserve the meaning of the seed, the integer random
bounds, the input order, and the fact that the original list is left intact.
Think about Lua's 1-based indexes before translating the loop.

Compare both implementations at three seeds and with empty, singleton, and
ordinary lists. Also assert that the outputs are permutations. A
permutation property can catch bugs even when you lack a reference output.
Once yours is working, compare it with the Python version in Balsa and
explain any difference. Submit the port, comparison command, and one example
of a mistake the comparison caught.
