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

Some checking can itself be automated. Ahmed, Devanbu, Treude, and Pradel
found that LLMs could take over some software-engineering annotation
tasks with agreement close to that of human raters. They studied when
that substitution worked and how to decide which cases to delegate.
[Ahmed et al., *Can LLMs Replace Manual Annotation of Software Engineering Artifacts?* (MSR 2025)](https://www.software-lab.org/publications/msr2025_LLM-annotation.pdf)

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
The [optional toolbox](toolbox.md) has more ideas for a redesign.
