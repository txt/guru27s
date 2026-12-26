"""Browse starter workflows, run one, and see its replay command."""

import argparse
import json
import shlex
import sys
from dataclasses import dataclass, replace
from pathlib import Path

from guru import COURSE_ROOT, config_from, run

PROFILES = ("classify", "regress", "optimize")


@dataclass(frozen=True)
class State:
    selected: int = 0
    result: dict | None = None
    message: str = ""
    quitting: bool = False
    print_replay: bool = False


def reduce(state, key):
    if key in ("j", "k"):
        step = 1 if key == "j" else -1
        return State((state.selected + step) % len(PROFILES))
    if key in ("q", "p"):
        return replace(state, quitting=True, print_replay=key == "p")
    return state


def replay(state):
    root = Path() if Path.cwd() == COURSE_ROOT else COURSE_ROOT
    return ["python3", str(root / "src/attic/guru/guru.py"), "--config",
            str(root / f"etc/guru/{PROFILES[state.selected]}.json")]


def step(state, key):
    state = reduce(state, key)
    if key in ("r", "\n"):
        try:
            return replace(state, result=run(config_from(replay(state)[-1])), message="")
        except (OSError, ValueError) as err:
            return replace(state, result=None, message=str(err))
    return state


def render(state):
    lines = ["Guru | Starter workflows", "j/k  select    r/Enter  run    p  print replay    q  quit", ""]
    for i, profile in enumerate(PROFILES):
        lines.append(("> " if i == state.selected else "  ") + profile)
    lines.extend(["", "Replay in batch:", shlex.join(replay(state))])
    if state.result is not None:
        result = state.result
        lines.extend(["", f"{result['metric']}: {result['value']} (baseline {result['baseline']})"])
    if state.message:
        lines.extend(["", state.message])
    return lines


def screen(window):
    state = State()
    while not state.quitting:
        window.erase()
        height, width = window.getmaxyx()
        for y, line in enumerate(render(state)[:max(0, height - 1)]):
            window.addnstr(y, 0, line, max(0, width - 1))
        window.refresh()
        key = window.getkey()
        state = step(state, {"KEY_DOWN": "j", "KEY_UP": "k", "KEY_ENTER": "\n"}.get(key, key))
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keys", help="Replay a key sequence headlessly and print JSON.")
    args = parser.parse_args()
    if args.keys is not None:
        state = State()
        for key in args.keys:
            state = step(state, key)
            if state.quitting:
                break
        print(json.dumps({"result": state.result, "replay": replay(state), "error": state.message},
                         sort_keys=True))
        return
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        parser.error("Use a real terminal, --keys for headless testing, or src/attic/guru/guru.py for batch.")
    try:
        import curses
    except ImportError:
        parser.error("This Python build lacks curses. Try macOS/Linux or use the batch interface.")
    try:
        state = curses.wrapper(screen)
        if state.print_replay:
            print(shlex.join(replay(state)))
    except curses.error as err:
        parser.error(f"Could not open the terminal ({err}). Check TERM or use batch.")


if __name__ == "__main__":
    main()
