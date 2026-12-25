Each *.py here is one way to choose the next row to label. It must define

    def score(b, r, q): -> a number

The unlabelled row with the highest score is labelled next.

    b, r   how much the row looks like the best labelled rows, and like
           the rest: two likelihoods from a Bayes classifier (0..1, and
           often tiny, so divide with care)
    q      the share of the budget not yet spent: 1 at first, 0 at the end

The docstring's first line is the strategy's description, shown in the
screen and by `active.py --list`. Files starting with "_" are ignored.

    python3 active.py --list              every strategy
    python3 active.py -how NAME --run     one of them, label by label
    python3 active.py --compare           all of them, many seeds
    python3 active.py --tui               h steps through them
