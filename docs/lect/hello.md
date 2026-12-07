| word | idea | spells |
|------|------|--------|
| **agents** | if an agent cannot use your software, it is not finished | API: the only door an agent can open<br>CLI: the dialect agents already speak |
| **attention** | don't do more; do more of what matters | KISS: keep it simple, stupid<br>80/20: most of the value lives in a fraction of the work |
| **abstraction** | separate the computing from the calling; swap a part -- a function, a scorer, a whole container -- and measure the cost | DRY: don't repeat yourself<br>DI: dependency injection -- pass the part in, don't hardwire it (here: a function; at scale: a container) |
| **audiences** | novices, experts, agents: one tool, three users | gulf of execution: can they tell it what they want? (Norman)<br>gulf of evaluation: can they tell what it did? |
| **affordances** | show what's offered: discoverable commands, options, checkable results | POLA: principle of least astonishment<br>SSOT: single source of truth |
| **assurance** | ironies of automation: someone must still know the details | GIGO: garbage in, garbage out<br>TDD: test-driven development |
| **ablation** | throw away what you don't need -- then measure what it cost | YAGNI: you aren't gonna need it<br>MVP: minimum viable product |
| **acronyms** | the spells cast by gurus | for examples, see above |

The project's TUI is where these words meet the screen: affordances
drawn for human audiences, over the same engine the agents call.


 Terminal User Interfaces (Software & Developer Tools)

In the tech world, TUIs—text-based interfaces that run directly inside a command-line terminal—have seen a massive renaissance among developers.
• Speed and Low Overhead. Unlike bloated Electron apps or heavy web dashboards, TUIs start instantaneously, consume minimal RAM, and can be navigated entirely via keyboard shortcuts without touching a mouse.
• Modern Tooling Frameworks. The rise of modern libraries—such as Ratatui (Rust), Textual (Python), and Bubble Tea (Go)—has made it vastly easier to build rich, responsive terminal apps complete with mouse support, smooth layouts, and vibrant colors.
• AI and Cloud Workflows. As developers spend more time working over SSH on remote servers, managing containers (e.g., k9s, lazydocker), or interacting with terminal-based AI coding agents, TUIs provide a seamless way to visualize data without leaving the command line.



# Hello, guru: software for agents

[Home](../../README.md) · [Setup](../../starter/README.md) · [Project](project.md)

**Agents amplify the costs of bad software architecture**.

**If an agent cannot use your software, your software is not finished.**

## Back to the future

The problem sounds new: an agent must discover what software can do,
choose a legal action, run it, and tell whether it worked. The tools for
solving much of it are familiar. Unix gave us commands, pipes, text
streams, and exit status. WEKA gave us interchangeable learners and
repeatable experiments. Bring those ideas forward. Give the human and the
agent a way to do the same work, and give both evidence that the work is
done.

Watch the instructor run one operation three ways. You can follow along
from the screen, with no installation or programming needed before census.
If you want to try it yourself, run this from the course root:

```sh
python3 starter/guru.py --config starter/config/classify.json
```

Then launch the [Textual starter](textual.md), choose **Classification**,
and run it with **Ctrl+R**. Press **F6** to print the replay command, then run
it in the shell. Finally, give an agent your goal and
`python3 starter/guru.py --describe`. Ask it to find and run the workflow
and cite the output it used to check its answer.

In that demo, look for what the tool tells each user: what is possible, what
will happen, and whether it worked. Where does someone need help? Could
they pass the command to a colleague on a different system? Read
[Are you a guru?](ru_a_guru.md) for the habits behind these questions.

## The premise

Design software as if its primary user has no eyes, no mouse, and no patience.
Increasingly, that user is an AI agent. Every application action and report
available through an interactive interface must also be available in
non-interactive batch mode from a CLI. No business logic should be trapped
inside a GUI or TUI.

We build software that people and agents can use through the same
commands. The project starts with working data-mining code.

![One core, many clients](diagrams/common-core.svg)

## Who does the checking?

Automation changes the human job. Bainbridge observed that when an
automated process handled routine work, operators were still expected
to notice trouble and take over. The better the automation worked,
the less practice they had at taking over. [Lisanne Bainbridge, *Ironies of Automation* (1983)](https://www.sciencedirect.com/science/article/abs/pii/0005109883900468)

In software, AI can make a patch cheap to produce while leaving someone
else to check whether it works. Baltes, Cheong, and Treude studied how
developers talk about low-quality AI output and the extra work it creates
for reviewers and maintainers. [*An Endless Stream of AI Slop* (IEEE Software, 2026)](https://assets.empirical-software.engineering/pdf/ieeesw26-ai-slop.pdf)

In our demo, ask one question: **If the agent reports success and the
result looks wrong, what can you inspect or rerun yourself?** The papers
are optional reading.

## What you'll do

In the first two meetings, watch a run, find one command, and explain
what the output tells you. You can do this from the instructor's screen.
After census, you'll port a small Lua function, extend a Textual screen,
and check that the batch command gives the same result.

## Where these ideas show up

- [One operation in the TUI and in batch](textual.md#follow-one-interaction-through-the-source)
- [Baselines, trees, ensembles, and active learning](data-mining.md)
- [Commands that compose and scoring policies you can swap](engineering.md#composition-policy-and-scale)
- [Configuration, validation, and replay](configuration.md)
- [Test oracles and diagnosing failures](engineering.md#contracts-and-test-oracles)
- [Portability and the team handoff](engineering.md#portability-and-clean-checkout) · [Exchange exercises](exchanges.md)

The [schedule](../../README.md#schedule) lists the required work.
## The software guru's toolbox

Use this as a reference when a project needs an idea. The course map
above links the material taught in class.

<details>
<summary>Expand the full toolbox</summary>

| Principle | Why it matters for agents |
|---|---|
| **[Architecture](textual.md#follow-one-interaction-through-the-source)** | |
| Data / model / dialog; MVC | Separate information, decisions, and interaction. |
| Three-tier architecture | Separate presentation, computation, and persistence. |
| Separation of concerns | Change one thing without breaking another. |
| Information hiding | Agents need contracts, not entire implementations. |
| Ports and adapters | GUI, CLI, API, and agent interfaces share one core. |
| Single source of truth (SSOT) | Derive consistent interfaces, schemas, and documentation from canonical definitions. |
| **[Programming](engineering.md#composition-policy-and-scale)** | |
| Program into the data | Replace complicated control logic with inspectable data. |
| DSLs | Give agents a compact vocabulary of legal operations. |
| Higher-order functions (HOFs) | Make policies, scoring functions, and algorithms interchangeable. |
| Functional programming | Minimize hidden state and side effects. |
| Functional core, imperative shell | Isolate effects from deterministic logic. |
| Declarative programming | Specify what is wanted rather than every step. |
| Reflection and introspection | Let software describe itself. |
| Metaprogramming | Generate code, tests, documentation, and interfaces from common specifications. |
| **[The Unix philosophy](engineering.md#composition-policy-and-scale)** | |
| Modularity | Small tools that do one thing well. |
| Composition; pipes and filters | Combine tools through explicit inputs and outputs. |
| Clarity, separation, simplicity | Reduce unnecessary complexity. |
| Transparency | Make internal operations inspectable. |
| Representation | Encode knowledge in data so logic can be simple. |
| Least surprise | Consistent conventions reduce mistakes. |
| Silence | Avoid unnecessary output that consumes context. |
| Repair and robustness | Fail visibly with actionable diagnostics. |
| Economy and optimization | Minimize human, computational, and token costs; optimize when justified. |
| Generation | Derive repetitive artifacts automatically. |
| Diversity and extensibility | Support alternative approaches rather than one mandated solution. |
| **[Verification](engineering.md#contracts-and-test-oracles)** | |
| Test-driven development (TDD) | Give agents executable specifications. |
| Design by contract; types and schemas | Make preconditions, postconditions, and invariants explicit. |
| Property-based testing | Test general properties rather than isolated examples. |
| Metamorphic testing | Check relationships when correct outputs are unknown. |
| Differential and contract testing | Compare implementations and check interface parity. |
| Continuous integration | Rapid, independent feedback on agent-generated changes. |
| **[Reliability and safety](exchanges.md#assessment)** | |
| Dependency injection | Substitute implementations or test doubles. |
| Idempotence | Retry safely. |
| Transactions | Avoid partially completed changes. |
| Checkpointing and resumability | Resume interrupted tasks. |
| Least privilege | Limit the damage an agent can cause. |
| Sandboxing and trust boundaries | Isolate untrusted operations and data. |
| Dry runs, approval, and undo | Inspect consequences before committing. |
| Resource budgets, timeouts, cancellation | Bound time, tokens, money, and computation. |
| Rate limiting and backpressure | Avoid overwhelming services. |
| Versioning and compatibility | Preserve existing workflows. |
| **[Knowledge management](configuration.md#replay-and-compare)** | |
| Literate programming | Keep explanations close to implementations. |
| Progressive disclosure | Reveal information only when needed. |
| Provenance and audit logs | Know where information came from and reconstruct decisions. |
| Reproducibility | Replay experiments and operations. |
| Machine-readable documentation and capability discovery | Allow agents to discover commands, defaults, schemas, and constraints. |
| Structured diagnostics and observability | Expose errors, progress, and intermediate results; separate diagnostics from data output. |
| Context engineering | Retrieve relevant information rather than everything. |
| **[Experimental software engineering](data-mining.md)** | |
| WEKA-style component architecture | Swap implementations without changing experiments. |
| Evaluation-driven development | Measure whether software actually solves tasks. |
| Generate and select | Find good solutions among competing alternatives. |
| Ablation | Discover which components are necessary. |
| YAGNI / KISS | Avoid complexity whose benefits have not been demonstrated. |

</details>

[More design examples and the WEKA analogy](toolbox.md)
