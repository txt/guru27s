# Engineering the shared tool

[Course home](../../README.md) · [Project](project.md) · [Exchange cards](exchanges.md)

## Contracts and test oracles

Write down an operation's inputs, outputs, and invalid states before
generating more tests. A fixed Lua result is a differential oracle for the
port. A split invariant is an oracle for leakage. A property such as
“replaying a fixed run preserves the score” works even when the answer is
otherwise hard to compute. Use [the fall requirements
notes](https://github.com/txt/se26f/blob/main/docs/lect/n03.md) and
[testing notes](https://github.com/txt/se26f/blob/main/docs/lect/n05.md) as
companion material.

**Prac.** Try a regression request on symbolic labels or an impossible label
budget. Automate the failure, check that it exits with a useful message,
and show a valid neighboring request that still works.

## Discoverability and feedback

Give a recipient a goal and a checkout. Keep the command hidden until they
find it themselves. Distinguish a feature that is absent, a feature that is
present but hidden, and a feature the user found but could not safely use.
Show the current dataset, target, and settings before an operation runs.
Give the user a way to inspect the result afterward.

**Prac.** Carry out the [February exchange](exchanges.md#february-discover-and-recover).
Have an observer record the first false move, the cue that prompted it, and
what enabled the next step.

## Composition, policy, and scale

One scoring function should be interchangeable without duplicating the
runner. Read the prior lecture on [policy versus
mechanism](https://github.com/txt/guru26spr/blob/main/docs/lect/policymechanism.md).
Use pipes, an explicit data contract, and simple diagnostics when ordinary
shell tools can already do the work. A slow feedback loop makes debugging
and experimentation harder.

**Prac.** Swap one scorer or ranker, replay two comparable runs, and time
a relevant workflow on a small and a larger MOOT sample. Report versions,
row counts, CPU or wall time, and one change you would test next.

## Portability and clean checkout

A second machine is a test case with a fresh environment. Begin from the
repository and a saved run. Record OS, Python version, terminal, and any
dependencies or platform-specific steps. Test batch output independently of
the interface. Then run the TUI over SSH or in another supported terminal
and record terminal size, color assumptions, and key compatibility.

**Prac.** Complete the [March exchange](exchanges.md#march-replay-and-port).
Compare the outputs and document any tolerance. If the batch path works but
the screen fails, record those as separate observations.

## Results as decision support

A result helps only if someone knows what decision it can inform. Report
the metric, baseline, experiment settings, and limits. Say whether a change
was worth its CPU, effort, or label cost. Show a result that surprised you,
then ask whether it survives another seed or dataset.

**Prac.** Ask a recipient to explain one result using only the tool output
and run record. Rewrite the output if they guess a wrong baseline or
misidentify the setting that produced the result.

## Debugging and redesign

Start from what the recipient actually did. Save the command, isolate the
smallest failing input or key sequence, and write a test that fails for that
reason. Fix it, then ask another person to rerun the task or replay the
recorded interaction. Compare time, errors, or hints before and after.

**Prac.** Shrink one handoff failure and demonstrate the failing and passing
tests. See [the fast debug loop](ru_a_guru.md#5-optimize-the-debug-cycle) and
[the fall debugging lecture](https://github.com/txt/se26f/blob/main/docs/lect/n11.md).

## Midterm review

- Identify train/test leakage in a small example and state an invariant.
- Trace a tree prediction and explain what changes with an ensemble.
- Explain a budget comparison and choose an appropriate baseline.
- Given a config and CLI override, predict the effective run.
- Draw the boundary between computation, state, and terminal rendering.
- Turn a report from a tool exchange into a reproducible test.
