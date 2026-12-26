# Software configuration

[Home](../../README.md) · [Project](project.md) · [Exchange cards](exchanges.md)

A configurable product has more than one legitimate behavior. A learner's
seed changes the sample, its tree count changes fit cost, and an acquisition
budget changes how many objective values it may inspect. The configuration
is part of the experiment. It is also an interface that people and agents
have to understand.

## Declare the contract

Start with a single description of the available tasks, permitted choices,
defaults, and constraints. Examples from Guru:

| Choice | Constraint or effect |
|---|---|
| Task | Classification, regression, and optimization offer different metrics and options. |
| Target | A symbolic class fits classification. A numeric objective fits regression. |
| Seed | Changes the split and the sampling. Save it if the result needs to be repeated. |
| Tree count | Applies to classification and regression. Optimization uses its chosen ranker. |
| Budget | Must pay for warm starts and final checks and fit the available training pool. |

There are three configuration sources in the starter, in order from lowest
to highest priority: built-in defaults, the JSON file, and CLI overrides.
`--describe` exposes available tasks and settings. The result emits the
effective configuration, so a client can tell which value won. Validate
the merged configuration before starting expensive work. For student tools,
show the effective values before running and make errors name the setting,
the bad value, and at least one permitted alternative.

## Replay and compare

```sh
python3 src/attic/guru/guru.py --config etc/guru/classify.json --trees 30 > run.json
python3 -c 'import json; print(json.dumps(json.load(open("run.json"))["config"]))' > replay.json
python3 src/attic/guru/guru.py --config replay.json
```

Repeat with a seed override. Then run once with an invalid override and
check the exit status and diagnostic. Next, design a config for another
workflow and exchange it with a teammate. Can they tell which differences
are intentional? For a report, record the code and data revisions as well
as the effective configuration. A seed alone cannot identify a changed
input table. During the March milestone, reproduce the same run on a
second environment.

## Beyond a settings file

- **Policy and mechanism.** Selecting a ranker belongs in the config.
  Sorting test rows and checking the budget are shared mechanisms.
- **Combinatorial testing.** Interactions matter. Test a few noteworthy
  combinations plus the boundaries. For example, check the minimum budget
  on a small pool and both strategies on the same seed.
- **Compatibility.** Change a default, then replay a saved run that contains
  the old effective value. If you rename a setting, say how old configs are
  read or rejected.
- **Provenance.** Configuration describes an intended run. Record the
  versions, data, actual outcomes, and failures alongside it.
- **Operational configuration.** Environment variables can supply a data
  location such as `MOOTOPT`. Separate machine-local paths from choices that
  affect the result. Never put credentials in example configs.

Compare this structure with the previous course's
[Shell + Make material](https://github.com/txt/guru26spr/blob/main/docs/lect/w4shmake.md).
A shell loop or a Make target can rerun the same operation across a grid of
configurations. Make this possible before adding a custom batch scheduler.
