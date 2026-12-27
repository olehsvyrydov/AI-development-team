# Python Diagnostics — commands for measuring a change

The commands a review of Python reaches for, as they are typed. Run them in the scratch copy of the change.
The first part needs the interpreter alone: `python3` stands for the interpreter of the project's environment,
`uv run python` in a project that uv manages and `.venv/bin/python` otherwise. In a project that uv manages,
run `uv lock --check` of the Dependencies section first: `uv run` brings the lock file in line with
`pyproject.toml` before it does anything else, and the check passes afterwards.

The tools of the second part install nothing into the project. One that only reads files runs through `uvx`,
in an environment of its own. One that imports or resolves the project's packages (coverage, pytest, mypy)
runs through `uv run --with`, on top of the project's environment. Both fetch a tool that is not yet in the
user's cache. `uvx --offline TOOL --version` and `uv run --offline --no-project --with TOOL TOOL --version`
say whether it is there, and write nothing into the project. The second answers for the interpreter that
`.python-version` or `.venv` names; where only `requires-python` bounds the interpreter, add `--python` with
its version. A tool that is not there is missing in the sense of `review-toolbox.md`: advise it, and run it
once the requester agrees. Each command was run on Python 3.12 before it was written here.

## Where the time goes

```bash
python3 -m cProfile -o prof.out app.py
python3 -c 'import pstats; pstats.Stats("prof.out").sort_stats("tottime").print_stats("app.py", 10)'
```

The second command prints the functions with the most time of their own, limited to the files whose path
holds `app.py`: name the package of the change there. For a program that is already written to be run, a
sampling profiler costs less and sees the whole stack:

```bash
uvx py-spy record -d 30 -f raw -o spy.txt -- python3 app.py
awk '{n=$NF; $NF=""; k=split($0,f,";"); c[f[k]]+=n; t+=n}
     END{for(m in c) printf "%5.1f%%  %s\n", 100*c[m]/t, m}' spy.txt | sort -rn | head
```

## Time for one call, and how it grows

```bash
python3 -m timeit -s 'from app import join_slow' 'join_slow(1000)'
python3 -m timeit -s 'from app import join_slow' 'join_slow(2000)'
```

Double the input. A time that doubles is linear; one that grows fourfold is quadratic, and the finding.

```bash
python3 -X importtime -c 'import app' 2>&1 | sort -t'|' -k2 -n | tail      # what makes start-up slow
```

## What it allocates, and what it keeps

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.take_snapshot()
for key in range(500):
    operation(key)
after = tracemalloc.take_snapshot()
for stat in after.compare_to(before, "lineno")[:5]:
    print(stat)                    # file:line, the bytes it still holds and how many blocks
```

Memory that is still held after the loop, growing with the number of calls, is the evidence of a leak.

## Development mode

```bash
python3 -X dev app.py 2>&1 | grep -E 'ResourceWarning|took [0-9.]+ seconds'
```

`-X dev` reports a file or a socket that was never closed, and in `asyncio` every step of the event loop that
ran longer than 100 ms: `Executing <Task …> took 0.301 seconds` names the coroutine that blocked it. Read the
output: a warning raised while an object is destroyed does not change the exit code, also with `-W error`.

## Threads

Python has no race detector. A race is found by reading for a read and a write of shared state with a call
between them, and made likely by shortening the interval at which the interpreter switches threads:

```python
import sys

sys.setswitchinterval(1e-6)        # the default is 0.005 seconds
got, want = run_the_workers()
print(f"counted {got} of {want}: {want - got} updates lost")
```

Lost updates confirm the race. A clean run confirms nothing.

## A process that hangs

```bash
python3 -X faulthandler app.py &
kill -ABRT $!                      # prints the Python stack of every thread, then ends the process
```

## Tests and coverage

```bash
PYTHONPATH=. python3 -X dev -m unittest discover -s tests
uv run --with coverage coverage run --branch --source=. -m unittest discover -s tests &&
  uv run --with coverage coverage report --show-missing --skip-covered
PYTHONPATH=. uv run --with pytest --with hypothesis pytest -q tests/test_props.py
```

Coverage and pytest import the project's packages, so they run on top of its environment. `uv run` brings
the lock file in line with `pyproject.toml` and the environment in line with the lock file, then adds the
tool for the one command, on the project's interpreter: the tool is written neither into the environment nor
into the lock file. A project that uv does not manage names its interpreter:
`uv run --no-project --python .venv/bin/python --with coverage coverage run …`. Through `uvx` these tools run
in an environment of their own, on another interpreter, where the first import of a dependency fails.

A project with pytest runs `uv run --with pytest-cov pytest --cov --cov-branch` instead. A property test finds
what an example misses: state carried from one call to the next, the empty input, the largest one.

## Static checks a review imposes

```bash
uvx ruff check --no-cache --select E,F,B,S,ASYNC,UP,SIM,PLE --output-format concise .
uv run --with mypy mypy --no-error-summary app.py       # add --strict for code that claims to be fully typed
uvx bandit -q -r . -f txt
```

| Rule set of ruff | Finds |
|---|---|
| `B` | a mutable default argument, a loop variable captured by a closure, an exception raised without its cause |
| `S` | `pickle`, `eval`, `subprocess` with a shell, a weak hash, a query built by formatting, a bind to every interface |
| `ASYNC` | a blocking call inside `async def`, such as `time.sleep` or a synchronous request |
| `E`, `F`, `PLE` | a bare `except`, an undefined name, an unused import |

A project's `per-file-ignores` still apply; `--isolated` runs without its configuration.

Without `--strict`, mypy checks the functions that have annotations: it finds an `Optional` value used without
a check, also one that a dependency returns. For that it resolves the project's imports, so it runs on top of
the project's environment like the test tools; in a project that uv does not manage,
`uv run --no-project --python .venv/bin/python --with mypy mypy app.py`. On that interpreter mypy also checks
for the project's version of Python. Where it cannot find a dependency it reports `import-not-found` and says
nothing about what the dependency returns. Each hit is a candidate.

## Dependencies

```bash
# in a project that uv manages, before any `uv run`:
uv lock --check                                               # the lock file matches pyproject.toml, or exit 1
uv export -q --frozen --no-dev --no-emit-project --format requirements-txt > locked.txt
uvx pip-audit -r locked.txt --disable-pip                     # known vulnerabilities of exactly what is pinned
uvx pip-audit -r requirements.txt --no-deps --disable-pip     # for a pinned requirements file without hashes
```

`--no-dev` keeps the audit to what ships. A project without a lock file, or with unpinned requirements, has
that as its finding: the audit of an unpinned file describes one moment only. Pins without hashes are a
suggestion.

## Advised when missing

A memory profiler that follows native allocations (memray) and a line profiler with CPU, memory and GPU
(scalene) settle what `tracemalloc` and `cProfile` leave open. pyright is the second type checker, and reads
a project configured for it.
