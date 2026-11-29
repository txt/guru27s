"""Textual front end for the same Guru workflows exposed by the batch CLI."""

import csv
import os
import shlex
from pathlib import Path

from textual import on
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, Select, Static

from guru import COURSE_ROOT, TASKS, config_from, run

FIXTURES = [
    ("Signals · symbolic class", "starter/data/signals.csv"),
    ("Latency · numeric target", "starter/data/latency.csv"),
    ("Settings · two objectives", "starter/data/settings.csv"),
]
MOOT_DATASETS = [
    ("MOOT · Diabetes", "classify/diabetes.csv"),
    ("MOOT · Auto93 settings", "optimize/misc/auto93.csv"),
]


def datasets(moot):
    prefix = Path("~/gh/moot") if moot == Path.home() / "gh/moot" else moot
    return FIXTURES + [(name, str(prefix / path)) for name, path in MOOT_DATASETS
                       if (moot / path).is_file()]


def replay_args(cfg):
    root = Path() if Path.cwd() == COURSE_ROOT else COURSE_ROOT
    argv = ["python3", str(root / "starter/guru.py"), "--task", cfg["task"],
            "--dataset", cfg["dataset"], "--seed", str(cfg["seed"])]
    if "trees" in cfg:
        argv += ["--trees", str(cfg["trees"])]
    return argv


class GuruApp(App):
    TITLE = "Software Gurus"
    SUB_TITLE = "Experiment workbench"
    BINDINGS = [("ctrl+r", "run_workflow", "Run workflow"),
                ("f6", "print_replay", "Print replay & exit"),
                ("ctrl+q", "quit", "Quit")]
    CSS = """
    Screen { background: #0d1722; color: #dcecf5; }
    Header, Footer { background: #142636; color: #cae7f5; }
    #intro { padding: 1 2; color: #7ce2d1; text-style: bold; }
    #workspace { height: auto; padding: 0 1; }
    .panel { border: round #39617a; padding: 0 1; height: 1fr; }
    #settings { width: 37%; min-width: 26; }
    #results { width: 63%; min-width: 32; }
    .heading { color: #7ce2d1; text-style: bold; margin-top: 1; }
    Label { color: #aac7d9; }
    Input, Select { height: 3; }
    #run { margin-top: 1; }
    #history { height: 12; margin-top: 1; }
    #status { min-height: 2; margin-top: 1; }
    #replay { min-height: 2; color: #aadbea; }
    .error { color: #ffb193; }
    .narrow #workspace { layout: vertical; }
    .narrow #settings, .narrow #results { width: 1fr; min-width: 0; height: auto; }
    .narrow #history { height: 8; }
    """

    def __init__(self, moot=None):
        super().__init__()
        self.moot = Path(moot or os.getenv("MOOT_HOME", "~/gh/moot")).expanduser().absolute()
        self.last_argv = None

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Select data and a task. Run it here, then replay it in batch.", id="intro")
        with VerticalScroll():
            with Horizontal(id="workspace"):
                with Vertical(id="settings", classes="panel"):
                    yield Static("Configure a run", classes="heading")
                    yield Label("Dataset")
                    yield Select(datasets(self.moot), value=FIXTURES[0][1], allow_blank=False, id="dataset")
                    yield Label("Task")
                    yield Select([(task.title(), task) for task in TASKS],
                                 value=TASKS[0], allow_blank=False, id="task")
                    yield Label("Seed")
                    yield Input("42", type="integer", id="seed")
                    yield Label("Trees", id="tree-label")
                    yield Select([("1 · single tree", 1), ("30 · ensemble", 30)],
                                 value=1, allow_blank=False, id="trees")
                    yield Button("Run workflow", variant="primary", id="run")
                with Vertical(id="results", classes="panel"):
                    yield Static("Run history", classes="heading")
                    yield DataTable(id="history", zebra_stripes=True)
                    yield Static("Ready. Choose a dataset and run a task.", id="status", markup=False)
                    yield Static("Replay command appears after a successful run.", id="replay", markup=False)
        yield Footer()

    def on_resize(self, event):
        self.screen.set_class(event.size.width <= 72, "narrow")

    def on_mount(self):
        self.query_one(DataTable).add_columns("Task", "Seed", "Model", "Metric", "Score", "Baseline", "Dataset")

    @on(Select.Changed, "#task")
    def show_applicable_settings(self, event):
        show = event.value != "optimization"
        self.query_one("#tree-label").display = show
        self.query_one("#trees").display = show

    @on(Button.Pressed, "#run")
    def run_button(self):
        self.action_run_workflow()

    def action_run_workflow(self):
        status = self.query_one("#status", Static)
        task = self.query_one("#task", Select).value
        try:
            seed = self.query_one("#seed", Input).value.strip()
            if not seed:
                raise ValueError("Enter an integer seed from 1 to 2147483646.")
            cfg = config_from(task=task, dataset=self.query_one("#dataset", Select).value,
                              seed=int(seed), trees=None if task == "optimization"
                              else self.query_one("#trees", Select).value)
            result = run(cfg)
        except (OSError, ValueError, csv.Error) as err:
            status.add_class("error")
            status.update(f"Run stopped. {err}")
            return
        status.remove_class("error")
        self.last_argv = replay_args(cfg)
        path = Path(cfg["dataset"])
        self.query_one(DataTable).add_row(task, str(cfg["seed"]),
                                          str(cfg.get("trees", cfg.get("ranker"))),
                                          result["metric"].upper(), str(result["value"]),
                                          str(result["baseline"]), path.stem)
        status.update(f"Ran {path.name} · {result['train_rows']} train / {result['test_rows']} test rows.")
        self.query_one("#replay", Static).update(shlex.join(self.last_argv))

    def action_print_replay(self):
        if self.last_argv:
            self.exit(shlex.join(self.last_argv))
        else:
            self.query_one("#status", Static).update("Run a workflow before printing its replay command.")


if __name__ == "__main__":
    command = GuruApp().run()
    if command:
        print(command)
