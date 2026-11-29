# Software guru's toolbox

[Home](../../README.md) · [Hello](hello.md) · [Schedule](../../README.md#schedule)

This is a reference for project work. The required lectures and pracs
are on the schedule. Options such as transactions, DSLs, metaprogramming,
or rate limiting are useful if your design calls for them.


Draw from any discipline that makes software easier to discover, understand,
operate, compose, verify, and repair. These are candidate principles, not
mandatory patterns; prefer the simplest mechanism that meets the contract.

| Principle | Why it matters for agents |
|---|---|
| **Architecture** | |
| Data / model / dialog; MVC | Separate information, decisions, and interaction. |
| Three-tier architecture | Separate presentation, computation, and persistence. |
| Separation of concerns | Change one thing without breaking another. |
| Information hiding | Agents need contracts, not entire implementations. |
| Ports and adapters | GUI, CLI, API, and agent interfaces share one core. |
| Single source of truth (SSOT) | Derive consistent interfaces, schemas, and documentation from canonical definitions. |
| **Programming** | |
| Program into the data | Replace complicated control logic with inspectable data. |
| DSLs | Give agents a compact vocabulary of legal operations. |
| Higher-order functions (HOFs) | Make policies, scoring functions, and algorithms interchangeable. |
| Functional programming | Minimize hidden state and side effects. |
| Functional core, imperative shell | Isolate effects from deterministic logic. |
| Declarative programming | Specify what is wanted rather than every step. |
| Reflection and introspection | Let software describe itself. |
| Metaprogramming | Generate code, tests, documentation, and interfaces from common specifications. |
| **The Unix philosophy** | |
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
| **Verification** | |
| Test-driven development (TDD) | Give agents executable specifications. |
| Design by contract; types and schemas | Make preconditions, postconditions, and invariants explicit. |
| Property-based testing | Test general properties rather than isolated examples. |
| Metamorphic testing | Check relationships when correct outputs are unknown. |
| Differential and contract testing | Compare implementations and check interface parity. |
| Continuous integration | Rapid, independent feedback on agent-generated changes. |
| **Reliability and safety** | |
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
| **Knowledge management** | |
| Literate programming | Keep explanations close to implementations. |
| Progressive disclosure | Reveal information only when needed. |
| Provenance and audit logs | Know where information came from and reconstruct decisions. |
| Reproducibility | Replay experiments and operations. |
| Machine-readable documentation and capability discovery | Allow agents to discover commands, defaults, schemas, and constraints. |
| Structured diagnostics and observability | Expose errors, progress, and intermediate results; separate diagnostics from data output. |
| Context engineering | Retrieve relevant information rather than everything. |
| **Experimental software engineering** | |
| WEKA-style component architecture | Swap implementations without changing experiments. |
| Evaluation-driven development | Measure whether software actually solves tasks. |
| Generate and select | Find good solutions among competing alternatives. |
| Ablation | Discover which components are necessary. |
| YAGNI / KISS | Avoid complexity whose benefits have not been demonstrated. |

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
