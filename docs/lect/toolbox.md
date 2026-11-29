# Software guru's toolbox

[Home](../../README.md) · [Hello](hello.md) · [Schedule](../../README.md#schedule)

This is a reference for project work. The required lectures and pracs
are on the schedule. Options such as transactions, DSLs, metaprogramming,
or rate limiting are useful if your design calls for them.


Draw from any discipline that makes software easier to discover, understand,
operate, compose, verify, and repair. These are candidate principles, not
mandatory patterns; prefer the simplest mechanism that meets the contract.

[Full toolbox in the opening lecture](hello.md#the-software-gurus-toolbox)

### Especially interesting teaching opportunities

- **DSLs:** Instead of asking an LLM to generate arbitrary Python, give it a small language in which legal actions are easy to express and illegal actions are difficult or impossible to express.
- **HOFs:** Instead of rewriting an algorithm, supply a different scoring function, distance function, stopping rule, or selection policy.
- **TDD:** Tests become executable instructions to agents, providing independent feedback on whether a requirement was understood.
- **SSOT:** Define something once, then derive GUI/TUI controls, CLI arguments, validation rules, documentation, and agent tool schemas.
- **Unix:** Fifty years of experience designing software whose users are often other programs.

## A WEKA for agents?

WEKA provides interchangeable learning components, common data representations,
evaluation protocols, and an Experimenter for systematic comparisons.
What would the equivalent look like for agent-oriented tools?

| WEKA | Agent-oriented equivalent |
|---|---|
| Instances | Tasks, context, evidence |
| Filters | Context selection and compression |
| Classifiers | Reasoning and decision strategies |
| Meta-learners | Agent composition and orchestration |
| Evaluation | Success, cost, reliability |
| Experimenter | Agent strategy tournaments |
| KnowledgeFlow | Composable agent workflows |

Rather than engineering one elaborate agent, build reusable components,
compose candidate workflows, and experimentally find effective ones.
