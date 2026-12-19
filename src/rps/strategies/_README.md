Each *.py here is a player. It must define

    def play(me, them): -> "rock" | "paper" | "scissors"

`me` and `them` are lists of the moves played so far this match (oldest
first). The docstring's first line is the strategy's description, shown
in the TUI and by `rps.py -list`. Files starting with "_" are ignored.
Saved edits reload live, even mid-match.

    python3 rps.py -name NAME -edit   open one in $EDITOR (a new NAME
                                      starts from a template)
    python3 rps.py -list              every strategy, and any that are broken
