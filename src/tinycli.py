# tinycli.py : functions -> command line, from signatures and docstrings.
# The best of click (subcommands, help) and fire (no setup), in ~50 lines.
#   @cmd                        def match(a, b, n=1000, each=False): "..."
#   main()                      $ prog match human rock -n 50 --each
# No default -> positional. Default -> --name VALUE (or -n), typed like
# the default; a False default -> a flag. Docstrings are the help.
# With no @cmd at all, every public function in the script is a command.
import inspect, sys

CMDS = {}
def cmd(f):  CMDS[f.__name__] = f; return f

def coerce(s, like=None):
  "s as the type of `like`; with no `like`, as int, float or str."
  if isinstance(like, bool): return s.lower() not in ("0", "false", "no")
  if like is not None and not isinstance(like, str): return type(like)(s)
  for t in (int, float):
    try: return t(s)
    except ValueError: pass
  return s

def params(f):
  ps = list(inspect.signature(f).parameters.values())
  opts = [p for p in ps if p.default is not p.empty]
  firsts = [p.name[0] for p in opts]
  short = {p.name: "-" + p.name[0] for p in opts    # -x, if unambiguous
           if firsts.count(p.name[0]) == 1 and p.name[0] != "h"}
  return [p for p in ps if p.default is p.empty], opts, short

def usage(f):
  pos, opts, short = params(f)
  flag = lambda p: "|".join(filter(None, [short.get(p.name),
                                          "--" + p.name]))
  arg = lambda p: (f"[{flag(p)}]" if p.default is False else
                   f"[{flag(p)} {p.name.upper()}={p.default}]")
  return " ".join([f.__name__] + [p.name.upper() for p in pos] +
                  [arg(p) for p in opts])

def doc(f):  return inspect.getdoc(f) or ""

def call(f, args):
  pos, opts, short = params(f)
  named = {"--" + p.name: p for p in opts}
  named |= {short[p.name]: p for p in opts if p.name in short}
  vals, kw = [], {}
  while args:
    a = args.pop(0)
    if a in ("-h", "--help"): return print(usage(f) + "\n\n" + doc(f))
    k, _, v = a.partition("=")
    if p := named.get(k):
      flag = p.default is False and not v
      kw[p.name] = True if flag else coerce(v or args.pop(0), p.default)
    elif a.startswith("-") and not isinstance(coerce(a), (int, float)):
      sys.exit(f"unknown option {a}\nusage: {usage(f)}")
    else: vals.append(coerce(a))
  if len(vals) != len(pos): sys.exit(f"usage: {usage(f)}")
  return f(*vals, **kw)

def main(argv=None):
  argv = sys.argv[1:] if argv is None else list(argv)
  mine = CMDS or {k: v for k, v in vars(sys.modules["__main__"]).items()
                  if inspect.isfunction(v) and not k.startswith("_")
                  and v.__module__ == "__main__"}
  if len(mine) == 1 and (not argv or argv[0] not in mine):
    argv = [*mine] + argv                   # one command: no name needed
  if not argv or argv[0] not in mine:
    for f in mine.values():
      print(f"  {usage(f)}\n      {doc(f).split(chr(10))[0]}")
    ok = not argv or argv[0] in ("-h", "--help")
    return sys.exit(0 if ok else f"unknown command: {argv[0]}")
  return call(mine[argv[0]], argv[1:])
