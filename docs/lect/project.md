# Project: one data-mining tool, three kinds of users

[Home](../../README.md) · [Starter](../../starter/README.md) · [Exchange cards](exchanges.md) · [Grading policies](policies.md)

In teams of three, take over the supplied Balsa and active-learning code
and build a small WEKA-like tool. Use the existing classification,
regression, and optimization operations. Give them a shared batch command
and a TUI, and let the TUI show how to replay what it did. Observe novices,
power users, and agents using the software. Use the failures you observe
to decide which changes are worth making.

## Three populations

| User | Design objective |
|---|---|
| Novice | Make mistakes difficult to commit. |
| Power user | Make sophisticated workflows easy to compose and automate. |
| AI agent | Make functionality discoverable, executable, and verifiable. |

**Protect the novice. Empower the expert. Enable the agent.**

## Failures are findings

Students should not begin by designing an interface. They should begin by
watching people fail. Give novices and power users the existing software.
Observe what happens without intervening. Use these examples to help write your own task cards.

| Observation | Design response | Underlying SE principle |
|---|---|---|
| Novice attempts regression on a symbolic target | Disable incompatible operations | Constraints, design by contract |
| Novice selects an inappropriate evaluation metric | Offer metrics appropriate to the task | Context-sensitive affordances |
| Novice accidentally trains on test data | Enforce data partitioning | Invariants |
| Expert repeatedly enters the same commands | Save reusable workflows | Abstraction |
| Expert compares ten algorithms | Introduce batch experiments | Automation |
| Expert repeatedly modifies a scoring function | Support interchangeable scoring functions | HOFs |
| Agent cannot determine legal parameters | Expose a machine-readable schema | Introspection |
| Agent cannot reproduce a previous result | Record configurations and seeds | Reproducibility |

These are illustrative observations, not findings from a completed user study.
Students don't learn HOFs because HOFs are on the syllabus. They learn HOFs
because they observed a user problem that HOFs can solve.

## TUI versus GUI versus CLI

A TUI is not necessarily more automatable than a GUI. A badly designed TUI
can trap functionality inside interactive menus just as effectively as a GUI.

![Three kinds of users, one specification, one implementation](diagrams/shared-command.svg)

The TUI is a thin interactive layer over the batch system. Ideally, everything
the TUI does produces a command that can be saved, edited, and replayed.
Imagine a novice navigating the TUI and seeing this at the bottom of the screen
(illustrative syntax, not an existing verified CLI):

```sh
guru classify -f diabetes.csv --learner nb --seed 42
```

The novice is inadvertently learning how to become a power user.

**The TUI teaches the CLI. The CLI enables the agent.**

For this application, TUIs may be easier to develop, more useful, and more
general than GUIs. Make that an empirical question rather than an assumption.

## Beyond classical software engineering

| Discipline | Relevant ideas |
|---|---|
| Human-computer interaction | Affordances, cognitive walkthroughs, usability testing |
| Psychology | Cognitive load, recognition versus recall |
| Industrial engineering | Mistake-proofing (poka-yoke) |
| Programming languages | DSLs, type systems, grammars, HOFs |
| Knowledge engineering | Rules, constraints, metadata |
| Scientific methodology | Controlled experiments, reproducibility |
| Safety engineering | Fail-safe defaults, hazard analysis |
| Information theory | Concise representations, minimizing unnecessary information |
| Economics | Costs of automation versus repeated manual work |
| Software evolution | Refactoring in response to observed usage |

Poka-yoke is almost exactly the novice-user example: design a system such
that certain mistakes cannot happen, rather than instructing people not
to make them.

## From failures to tests to architecture

![Observe users, find failures, write tests, redesign, evaluate](diagrams/failures.svg)

Every observed failure should become a candidate regression test. Every
observed repeated workflow should become a candidate abstraction. Students
introduce new architecture and test whether it actually helps. This is TDD
 driven by observations of real users rather than merely imagined requirements.

## Milestones and submissions

Project marks are 33 for CSC 491 and 21 for CSC 591. P1–P10 each count for
one tenth of the project component. [Policies](policies.md) govern late
work and team participation. Submit a repository revision and short run
instructions through the course's submission channel. The first hands-on build begins
after census on January 26. Keep participant and
student records out of public repositories.

| Month | Submission | Minimum evidence |
|---|---|---|
| First build | **P1 · Feb 2. Port** | Runnable Python shuffle, comparison with Lua, and a permutation test. |
| First build | **P2 · Feb 2, in class. Screen** | One TUI action, a fixed workflow run in batch, and evidence that the results match. Use the smoke test rather than a formal peer exchange. |
| February | **P3 · Feb 9. Oracles** | Tests derived from two plausible failures, with a valid comparison case. |
| February | **P4 · Feb 23. Prototype** | A discoverable batch/TUI workflow, help, and one mistake prevented or explained. |
| February | **P5 · Feb 23, in class. Exchange** | A cold run by another team, one observed failure, and a runnable reproduction or test case. |
| March | **P6 · Mar 9. Configuration** | Documented defaults and precedence, one rejected config, and a saved effective config that replays. |
| March | **P7 · Mar 30, in class. Portability exchange** | Another team replays a result from a fresh checkout on a second environment. Record any intervention and show whether it agrees. |
| April | **P8 · Apr 13. Decision support** | A comparison of at least two settings on the same inputs, with a baseline and an explanation of what a user could decide from it. |
| April | **P9 · Apr 20, in class. Unfamiliar-task exchange** | A transcript or observation sheet for an unfamiliar human and agent task, with one evidence-backed redesign candidate. |
| April | **P10 · Apr 27. Redesign** | Repaired tool, regression test, and a before-and-after rerun by someone other than the author. Show any remaining limitation. |

Each monthly deliverable is graded in a [live demo with your tutor](exchanges.md#graded-demo-with-your-tutor). Start with a **three-minute team video** showing every required item for that month. Bring the working software so the tutor can ask you to run or change it.

For each formal exchange rotate the author, operator, and observer roles.
Work from the [task cards and rubric](exchanges.md). Use the same rubric
each month as the tasks get harder.

## Weekly pracs

| Date | In-class work |
|---|---|
| Jan 12 | **Guided tour.** Watch a starter run and point out where to find its result. No setup required. |
| Jan 19 | **Guided tour.** Find one operation in a demo. Say what the result tells you. No code to submit. |
| Jan 26 | **Prac 1.** Port the supplied [Lua shuffle](data-mining.md#prac-1-port-and-compare) to Python and compare fixed seeds. |
| Feb 2 | **Prac 2.** Add [one Textual screen](textual.md) over a batch operation. Check the two results. **Prac 3.** Start a test for a plausible mistake or a broken data invariant. |
| Feb 9 | **Prac 4.** Compare smart and random acquisition using the same seeds and label budget. |
| Feb 23 | **Prac 5.** Exchange the tool. Observe discovery, a first error, and recovery. |
| Mar 2 | **Prac 6.** Override a default, save the effective config, and replay it. |
| Mar 9 | **Prac 7.** Swap a scoring or ranking policy and measure runtime and result on the same inputs. |
| Mar 30 | **Prac 8.** Repeat a saved run on another platform and document the result. |
| Apr 6 | **Prac 9.** Ask another person to explain one result. Improve the output so the baseline and setting are clear. |
| Apr 13 | **Prac 10.** Shrink a reported failure, capture it as a test, and try a fix. |
| Apr 20 | **Prac 11.** Hand over an unfamiliar task to a human and an agent. Compare where each gets stuck. |
| Apr 27 | **Prac 12.** Demonstrate one before-and-after change on the same task. |

## What to observe

Ask whether a recipient can discover the task, choose a legal operation,
see the effective settings, recover from an error, and explain the result.
A power user should be able to extend a workflow by combining commands.
A developer adding a scorer should have one clear extension point and an
independent test. A tool that moves intact to another platform is stronger
evidence than one that works on its author's laptop.

The TUI makes a useful experiment because it travels over SSH and is easy
to drive with keys. Check whether this advantage survives a clean checkout
and unfamiliar use. Compare against the batch path, and report where
either interface gets in the way.
