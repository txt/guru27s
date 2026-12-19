<p align="center"><img width="900" src="etc/img/banner.png" alt="Software Gurus"></p>

# Software Gurus · Spring 2027

[Hello](docs/lect/hello.md) · [Setup](docs/lect/setup.md) · [Course map](#course-map) · [Schedule](#schedule) · [Project and teams](docs/lect/project.md) · [Policies](docs/lect/policies.md)

**Agents amplify the costs of bad software architecture.**

**If an agent cannot use your software, your software is not finished.**

## Back to the future

We’ll return to an old idea: small programs with clear inputs and outputs can
work together. Unix pipes, saved commands, and WEKA’s interchangeable learners
give us precedents for making tools discoverable and composable. Agents make
those ideas matter again. An agent that can find a command, see valid options,
and check the result can go farther than one that has to guess which button
to click.

In teams of three, you’ll take over real classification, regression, and
optimization code in Balsa and build a terminal interface over it. The same
workflows must also run in batch. Other teams will try your tool without your
help, including on a different platform. Their failures will tell you what
to fix and what to test.

## Course map

- **One tool, three users.** Build for novices, experts, and agents with a
  shared batch and terminal interface. [Hello](docs/lect/hello.md) · [Textual](docs/lect/textual.md)
- **Data mining and experiments.** Compare baselines, trees, ensembles, and
  active-learning strategies on the same data and budget. [Data mining](docs/lect/data-mining.md)
- **Composition and extension.** Separate computation from the interface.
  Swap a scorer, reuse a command, and measure the cost. [Composition and policy](docs/lect/engineering.md#composition-policy-and-scale)
- **Configuration and reproducibility.** Make settings discoverable,
  validate choices, and replay an effective configuration. [Configuration](docs/lect/configuration.md)
- **Verification and recovery.** Catch bad inputs, check the result, and
  turn a reported failure into a regression test. [Test oracles](docs/lect/engineering.md#contracts-and-test-oracles) · [Debugging](docs/lect/engineering.md#debugging-and-redesign)
- **Handoff and portability.** Watch someone else use the tool, try it on
  another platform, and use the evidence to improve it. [Project](docs/lect/project.md) · [Team exchanges](docs/lect/exchanges.md)

[Optional toolbox](docs/lect/hello.md#the-software-gurus-toolbox) has additional patterns to draw on
when a project needs them.

## Class logistics

**CSC 491-014 (9808) and CSC 591-014 (9812)** meet together on Tuesdays,
**4:30–7:15 p.m.**, in **02211 Textiles Complex**. First meeting January 12,
last meeting April 27. [Course policies](docs/lect/policies.md) cover grading,
communication, and the 591 essay.

**Midterm:** Tuesday, March 23, in class. **Final:** Tuesday, May 4,
3:30–6:00 p.m., the published slot for classes that start Tuesday at 4:30.
Census is January 25, reading day is April 28, and spring grades are due May
7 at 5 p.m. [NC State academic calendar](https://studentservices.ncsu.edu/calendars/academic-calendar/) · [NC State exam calendar](https://studentservices.ncsu.edu/calendars/exam-calendar/)

## Schedule

**Before the January 25 census:** come try the course. January 12 and 19
are guided sessions with short completion-only quizzes. You can follow
along with the instructor's screen or work with a partner. There is no
required install, coding assignment, team commitment, or project
submission before census. Setup instructions are available if you want
to try the demo early.

Submissions are due at the start of class unless marked **in class**.
Pracs are in-class activities. The numbered project submissions are specified
in the [project brief](docs/lect/project.md#milestones-and-submissions).

| Date | Lecture | In-class prac | Submission | Review |
|---|---|---|---|---|
| Jan 12 | [Hello, guru](docs/lect/hello.md) | Guided demo: follow one run from screen to shell | — | [Back to the future](docs/lect/hello.md#back-to-the-future) |
| Jan 19 | [A tour of terminal tools](docs/lect/tui.md#watch-before-prac-2) | Guided demo: find one command and explain one result | — | [Guru walkthrough](docs/media/guru-textual-demo.mp4) |
| Jan 26 | [Data mining with Balsa](docs/lect/data-mining.md) | [Prac 1. Port the Lua shuffle](docs/lect/data-mining.md#prac-1-port-and-compare) | — | [First-run checklist](docs/lect/setup.md) |
| Feb 02 | [Textual and test oracles](docs/lect/engineering.md#contracts-and-test-oracles) | [Prac 2. Extend one Textual screen](docs/lect/textual.md); Prac 3. Test one likely mistake | P1 port; P2 screen (**in class**) | [First tutor demo](docs/lect/exchanges.md#graded-demo-with-your-tutor) |
| Feb 09 | [Evaluation and label budgets](docs/lect/data-mining.md#active-learning) | Prac 4. Compare two acquisition strategies | P3 oracles | [Metrics and splits](docs/lect/data-mining.md) |
| Feb 16 | **Wellness Day. No class.** | — | — | — |
| Feb 23 | [Discoverability and feedback](docs/lect/engineering.md#discoverability-and-feedback) | Prac 5. February tool exchange | P4 first prototype; P5 exchange evidence (**in class**) | [Exchange card](docs/lect/exchanges.md#february-discover-and-recover) |
| Mar 02 | [Software configuration](docs/lect/configuration.md) | Prac 6. Override, save, and replay | — | [Configuration contracts](docs/lect/configuration.md) |
| Mar 09 | [Composition, policy, and scale](docs/lect/engineering.md#composition-policy-and-scale) | Prac 7. Swap a policy and measure the cost | P6 effective configuration | [Reproducible runs](docs/lect/configuration.md#replay-and-compare) |
| Mar 16 | **Spring break. No class.** | — | — | — |
| Mar 23 | **Midterm exam** | — | — | [Review topics](docs/lect/engineering.md#midterm-review) |
| Mar 30 | [Portability and clean checkout](docs/lect/engineering.md#portability-and-clean-checkout) | Prac 8. March tool exchange | P7 replay and portability (**in class**) | [Exchange card](docs/lect/exchanges.md#march-replay-and-port) |
| Apr 06 | [Results as decision support](docs/lect/engineering.md#results-as-decision-support) | Prac 9. Explain a surprising result | — | [Trade-offs](docs/lect/ru_a_guru.md#7-trade-offs-not-metrics) |
| Apr 13 | [Debugging and redesign](docs/lect/engineering.md#debugging-and-redesign) | Prac 10. Shrink a failure and write a test | P8 decision support | [Fast feedback](docs/lect/ru_a_guru.md#5-optimize-the-debug-cycle) |
| Apr 20 | [Agent handoff](docs/lect/exchanges.md#april-unfamiliar-task) | Prac 11. April tool exchange | P9 handoff evidence (**in class**) | [Rubric](docs/lect/exchanges.md#assessment) |
| Apr 27 | [Demonstrate the redesign](docs/lect/project.md#milestones-and-submissions) | Prac 12. Show a before-and-after result | P10 final project | [Project rubric](docs/lect/exchanges.md#assessment) |
| May 04 | **Final exam, 3:30–6:00 p.m.** | — | — | — |

[License](LICENSE.md)
