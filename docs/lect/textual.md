# Prac 2 · One screen, one batch command

[Home](../../README.md) · [TUI lecture and demos](tui.md) · [Setup](setup.md)

Start with the same shared operation you can run without a screen. The
[Textual starter](../../src/attic/guru/textual_tui.py) gives you a dataset picker,
configuration controls, a results table, and a replay command. The learner
and its configuration validation live in [the batch module](../../src/attic/guru/guru.py).

## Run the example

From the course checkout, install the optional TUI dependency in a virtual
environment and launch the app:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r src/attic/guru/requirements-tui.txt
.venv/bin/python src/attic/guru/textual_tui.py
```

On native Windows, use `.venv\Scripts\python.exe` instead of
`.venv/bin/python`. The batch CLI still works without Textual. Installing
[MOOT](setup.md) adds datasets to the picker.

1. Select the **Signals** dataset and choose **Regression**. Press
   **Run workflow** or **Ctrl+R**. Find the explanation for the invalid
   target. No result should be added to history.
2. Choose **Classification**. Select **MOOT · Diabetes** if installed.
   Run one tree, then 30 trees, with the same seed. Read the AUC and baseline
   in the results table. The bundled Signals demo is deliberately easy, so
   both models may score 100 there.
3. Press **F6** to leave the screen and print the replay command. Run it in
   your shell. Compare its metric, score, and baseline to the last TUI row.

[Watch the two-minute Guru walkthrough](../media/guru-textual-demo.mp4)
for the full sequence, including the replay in the shell.

## Follow one interaction through the source

`compose()` declares the widgets. When a button is pressed or a key
binding fires, the handler reads the fields, calls the shared core, then
updates the screen. If the core rejects a combination, the handler shows
the error and leaves the old results intact. Notice which decisions live
in the adapter and which also apply to the batch command.

## Extend it, then test it

Add one useful setting or one discoverable operation. For example, expose
the active-learning budget, show why `trees` is unavailable for optimization,
or let someone inspect which dataset a historical result used. Keep the
operation available in batch and include any new setting in the replay.

Run the supplied headless check:

```sh
.venv/bin/python -m unittest discover -s src/attic/guru -p test_textual_tui.py
```

Add one test that would fail if your change regressed. Drive the UI with
the test pilot, then compare with the batch output. Try one narrower
terminal and have someone else find your new feature unaided. Bring the
working command, the test, and one observation to the first tutor demo.
[Textual testing guide](https://textual.textualize.io/guide/testing/)
