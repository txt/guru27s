# Monthly tool exchanges

[Course home](../../README.md) · [Project](project.md) · [Policies](policies.md)

Give the receiving team a goal, the checkout, and any dataset or saved run
on the card. Give them time to discover the commands before offering help.
The authors observe. Use team identifiers in shared notes. Record the
first block, the hint given, whether the task finished, and the output
the recipient used to decide it worked.

## January: Smoke test

Run the provided seeded workflow on a fresh checkout. Do it through the
CLI and the TUI, then compare the results. This is an instructor-provided
check before the formal peer exchanges begin.

## February: Discover and recover

1. Find an operation available on the supplied data and complete it unaided.
2. Try a plausible mistake such as using a symbolic target for regression.
   Record whether the tool prevents it, flags it before computation, and
   suggests a valid alternative.
3. Replay the successful operation using a command the tool or its help
   reveals. Record the settings and result.

## March: Replay and port

1. On a clean checkout in another supported environment, discover how to
   install the tool and replay a supplied result. Use a second OS or
   execution environment, such as macOS to Linux over SSH.
2. Repeat the workflow in the TUI if both environments support it. Try a
   narrower terminal or a terminal without color. Record any platform
   edits, unavailable capabilities, and output differences.
3. Change one setting and run again. Find the effective value and explain
   how the change was applied. If the scores differ on the same run,
   preserve both outputs and state the tolerance you expected.

## April: Unfamiliar task

1. Give a human an unfamiliar goal. Give an agent the same goal and the
   batch interface, including its built-in help or capability description.
   Ask each to find a command and show how they verified success.
2. Interrupt a run or supply a bad path and try again. Check whether the
   error explains the recovery and whether retrying has unwanted effects.
3. Compose an existing workflow, such as replaying three seeds, without
   changing the application. Ask a developer where a new scorer would
   go and how they would test it.

## Assessment

Use the following criteria when applicable. For each, record **unaided**,
**with a hint**, or **could not finish**, with one observation. This measures
what another user could actually do.

| Criterion | Evidence |
|---|---|
| Discover functionality | The recipient finds a command, valid inputs, and the relevant help or schema without prompting. |
| Prevent mistakes and recover | The tool detects a plausible mistake early, gives an actionable diagnostic, and can be retried. |
| Show state and explain results | The recipient can name the task, target, config, baseline, and result from the tool's output. |
| Compose and extend | A user replays or combines operations. A developer can find and test a single extension point. |
| Work across interfaces and platforms | Batch and TUI agree on the same supported workflow. A clean checkout in a second environment can replay it. |

For grading each submission, use four equal parts: **runnable delivery**,
**correctness evidence**, **handoff or reproducibility**, and **engineering
judgment**. For the port, the handoff evidence is the comparison command.
For a formal exchange, include the observation record. For P10, show the
chain from one observed failure to a test, a change, and an independent
rerun. A well-documented failure can earn evidence and judgment credit.
