# Set up and run Guru

[Home](../README.md) · [Project](../docs/lect/project.md)

Use Python 3.10 or newer, Git, and a terminal. Install Lua or LuaJIT for the
first porting prac. The bundled Python batch examples use the standard
library. The [main TUI uses Textual](../docs/lect/textual.md). A small
`curses` example is optional and works on macOS and Linux or via WSL/SSH.

Clone the course and [MOOT](https://github.com/timm/moot). Install MOOT at
`~/gh/moot`. The bundled examples are small smoke tests. Use MOOT for actual
project experiments.

```sh
mkdir -p "$HOME/gh"
git clone https://github.com/txt/guru27s.git "$HOME/gh/guru27s"
git clone https://github.com/timm/moot.git "$HOME/gh/moot"
cd "$HOME/gh/guru27s"
```

If a checkout already exists, use it. The commands below assume the course
root. Both interactive adapters can also be launched using the full path
to the script. They find bundled assets in the course checkout.

```sh
python3 starter/guru.py --help
python3 starter/guru.py --describe
python3 starter/guru.py --config starter/config/classify.json
python3 starter/guru.py --config starter/config/regress.json
python3 starter/guru.py --config starter/config/optimize.json
```

For the interactive app and its install steps, see [Prac 2](../docs/lect/textual.md).

The classification smoke test reports **AUC 100.0**, baseline **50**, with
**90 training rows** and **30 test rows**. The toy dataset deliberately has an
easy signal. It checks the install and the batch/TUI agreement. It makes no
claim about performance on real datasets.

In Textual, press **Ctrl+R** to run the current workflow and **F6** to
exit and print its batch command. The optional `curses` example still runs
with `python3 starter/tui.py`. Try `python3 starter/tui.py --keys rq` for
a headless exercise with that smaller adapter. The Lua reference runs with
`lua starter/shuffle.lua 42 10` or with `luajit` in place of `lua`.

To try MOOT with the original active-learning runner:

```sh
MOOTOPT="$HOME/gh/moot/optimize" ARMS=knn,b1,b30,rand \
  python3 starter/active.py misc/auto93
```

For the course batch tool, copy one of the JSON files, change `dataset` to
a MOOT path such as `~/gh/moot/classify/diabetes.csv`, and pass your copy to
`--config`. Bundled `starter/data/` paths resolve from the course checkout.
Other relative dataset paths resolve from the working directory, and
`~` expands to your home directory. The course fixtures in [data/](data) are synthetic. For MOOT experiments,
record the dataset path and the MOOT commit along with the run settings.

## What is supplied

- [balsa.py](balsa.py) and [active.py](active.py) are from the instructor's
  [Balsa source snapshot](https://github.com/timm/enuf-dev/tree/402ccd7).
  The course copy of active learning restricts acquisition to the supplied
  training rows. The course wrapper also learns preprocessing on training
  rows and uses the training-fold objective scales during optimization.
- [guru.py](guru.py) is the batch entry point. The
  [Textual workbench](textual_tui.py) and [optional curses example](tui.py)
  are interactive adapters over it. The starter validates course
  configurations and reports an effective config with the score.
- [shuffle.lua](shuffle.lua) is adapted from the instructor's
  [Lua Balsa code](https://github.com/timm/enuf-dev/blob/8b444e1/balsa.lua).
  Upstream learner code is distributed under the [MIT license](LICENSE.md).
