"""A small batch interface over the course's Balsa and active-learning code."""

import argparse
import csv
import json
import math
import random
from pathlib import Path
from statistics import mean

import active
import balsa

COURSE_ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = {"task": "classification", "dataset": "starter/data/signals.csv",
            "seed": 42, "trees": 1}
OPT_DEFAULTS = {"ranker": "knn", "acquisition": "smart", "budget": 50}
BUILTIN_RANKERS = ("knn", "b1", "b30", "rand")
TASKS = ("classification", "regression", "optimization")


def describe():
    return {"tasks": {task: {"metric": metric}
                      for task, metric in zip(TASKS, ("auc", "mae", "win"))},
            "defaults": DEFAULTS, "optimization_defaults": OPT_DEFAULTS,
            "rankers": BUILTIN_RANKERS, "acquisition": ["smart", "random"],
            "precedence": ["defaults", "config file", "CLI overrides"]}


def config_from(path=None, **overrides):
    given = json.loads(Path(path).read_text(encoding="utf-8")) if path else {}
    if not isinstance(given, dict):
        raise ValueError("Config must be a JSON object.")
    given.update({k: v for k, v in overrides.items() if v is not None})
    task = given.get("task", DEFAULTS["task"])
    if task not in TASKS:
        raise ValueError(f"Unknown task {task!r}. Choose from {', '.join(TASKS)}.")
    defaults = dict(DEFAULTS)
    if task == "optimization":
        del defaults["trees"]  # The ranker determines ensemble size.
        defaults.update(OPT_DEFAULTS)
    unknown = given.keys() - defaults.keys()
    if unknown:
        raise ValueError(f"Settings unavailable for {task}: {', '.join(sorted(unknown))}.")
    cfg = defaults | given
    if not isinstance(cfg["dataset"], str) or not cfg["dataset"]:
        raise ValueError("dataset must be a nonempty path.")
    if task != "classification" and "dataset" not in given:
        raise ValueError(f"Set dataset explicitly for {task}.")
    for name, low, high in (("seed", 1, 2147483646), ("trees", 1, 30), ("budget", 9, 261)):
        if name in cfg and (type(cfg[name]) is not int or not low <= cfg[name] <= high):
            raise ValueError(f"{name} must be an integer in [{low}, {high}].")
    if task == "optimization":
        if cfg["ranker"] not in BUILTIN_RANKERS:
            raise ValueError(f"Choose a ranker from {', '.join(BUILTIN_RANKERS)}.")
        if cfg["acquisition"] not in ("smart", "random"):
            raise ValueError("acquisition must be smart or random.")
    return cfg


def read_rows(path):
    path = Path(path).expanduser()
    if path.parts[:2] == ("starter", "data"):
        path = COURSE_ROOT / path
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [[balsa.thing(cell) for cell in row]
                for row in csv.reader(stream, strict=True) if row]
    if len(rows) < 9 or not all(isinstance(x, str) and x for x in rows[0]):
        raise ValueError("Expected a header and at least eight data rows.")
    if len(set(rows[0])) != len(rows[0]):
        raise ValueError("Give every column a unique name.")
    for i, row in enumerate(rows[1:], 2):
        if len(row) != len(rows[0]):
            raise ValueError(f"Row {i} has {len(row)} cells. Expected {len(rows[0])}.")
        for name, value in zip(rows[0], row):
            if name[0].isupper() and value != "?" and (
                not isinstance(value, (int, float)) or not math.isfinite(value)
            ):
                raise ValueError(f"Row {i}: {name} expects a number or ?.")
    return rows


def goal_columns(header, rows, task):
    goals = [i for i, name in enumerate(header) if name[-1] in "+-!"]
    if not any(name[-1] not in "+-!X" for name in header):
        raise ValueError("Provide at least one input column.")
    if task == "classification":
        if len(goals) != 1 or not header[goals[0]].endswith("!") or header[goals[0]][0].isupper():
            raise ValueError("Classification requires one symbolic target such as decision!.")
    elif not goals or (task == "regression" and len(goals) != 1) or any(
        not header[i][0].isupper() or not header[i].endswith(("+", "-")) for i in goals
    ):
        raise ValueError(f"{task.capitalize()} needs numeric goals ending in + or -.")
    if any(row[i] == "?" for row in rows for i in goals):
        raise ValueError("Targets must be known for this evaluation.")
    return goals


def run(cfg):
    header, *rows = read_rows(cfg["dataset"])
    task, seed = cfg["task"], cfg["seed"]
    goals = goal_columns(header, rows, task)
    random.Random(seed).shuffle(rows)
    cut = len(rows) * 3 // 4
    previous, rng = vars(balsa.the).copy(), random.getstate()
    try:
        random.seed(seed)
        balsa.srand(seed)
        tb = balsa.Tbl([header, *rows[:cut]])
        test = [balsa.Row(row) for row in rows[cut:]]
        if task == "optimization":
            balsa.the.budget = cfg["budget"]
            if cfg["budget"] - balsa.the.check > min(len(tb.rows), balsa.the.pool):
                raise ValueError("Label budget exceeds the available training pool.")
            if len(test) < balsa.the.check:
                raise ValueError("Not enough held-out rows to check.")
            value = active.optimize(tb, tb.rows, test, active.RANKERS[cfg["ranker"]],
                                    cfg["acquisition"] == "smart")
            metric, baseline = "win", 0
        else:
            balsa.the.trees = cfg["trees"]
            balsa.the.rf = cfg["trees"] > 1
            at = goals[0]
            if task == "classification":
                labels = tb.cols.klass.labels
                if len(labels) < 2 or set(labels) != {row[at] for row in test}:
                    raise ValueError("Every class needs training and test examples. Try another seed or more data.")
            cols = tb.cols.x + ([tb.cols.klass] if task == "classification" else [])
            for row in test:
                row.labels = [None] * len(header)
                for col in cols:
                    row.labels[col.at] = balsa.tolabel(col, row[col.at])
            if task == "classification":
                def y(row): return row.labels[at]
                forest = balsa.Forest(tb, tb.rows, y)
                metric, baseline = "auc", 50
                value = balsa.aucs(forest.votes(test, y))
            else:
                def y(row): return row[at]
                forest = balsa.Forest(tb, tb.rows, y, balsa.Col)
                guess = mean(map(y, tb.rows))
                metric = "mae"
                baseline = mean(abs(y(row) - guess) for row in test)
                value = mean(abs(y(row) - forest.predict(row)) for row in test)
        if not math.isfinite(value):
            raise ValueError("Run produced a non-finite score. Check the data and settings.")
    finally:
        vars(balsa.the).clear()
        vars(balsa.the).update(previous)
        random.setstate(rng)
    return {"config": cfg, "metric": metric, "value": round(value, 6),
            "baseline": round(baseline, 6), "train_rows": cut, "test_rows": len(test)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--describe", action="store_true", help="Print capabilities and defaults as JSON.")
    parser.add_argument("--config", help="Path to a JSON configuration.")
    parser.add_argument("--task", choices=TASKS, help="Override the configured task.")
    parser.add_argument("--dataset", help="Override the configured CSV path.")
    parser.add_argument("--seed", type=int, help="Override the configured seed.")
    parser.add_argument("--trees", type=int, help="Override the configured ensemble size.")
    args = parser.parse_args()
    try:
        overrides = vars(args).copy()
        path = overrides.pop("config")
        listing = overrides.pop("describe")
        result = describe() if listing else run(config_from(path, **overrides))
        print(json.dumps(result, sort_keys=True, allow_nan=False))
    except (ValueError, OSError, csv.Error) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
