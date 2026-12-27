# Review — Python

Questions for a change in Python, with the evidence that settles each. They add to the three general lenses
what is specific to the language. The commands are in `python-diagnostics.md`.

## First pass

Before reading the diff, run the project's own gates, then those static checks of `python-diagnostics.md`
that are at hand, with the review's rule sets: ruff, the type checker, bandit, and the audit of the pinned
dependencies. Advise the ones that are missing. Record each with its version and result. What they report is a
list of candidates.

## The language

| Ask | Evidence that settles it |
|---|---|
| Is a default argument a list, a dict, a set or an object, shared by every call? | Two calls in a row, the second seeing the first; the lint rule |
| Does a closure or a lambda made in a loop read the loop variable later? | The callbacks, all returning the last value |
| Does `except:` or `except BaseException:` swallow `KeyboardInterrupt` and cancellation? Does `except Exception:` swallow a failure its caller needed? Is the cause kept when another error is raised? | The failure injected, and what the caller sees |
| Is a resource closed on every path: a file, a socket, a lock, a transaction? | `with`, or the warning of development mode |
| Is `is` used to compare values, or `==` to compare with `None`? Is a float compared for equality, or money held in one? | The case that differs |
| Does a function change an argument its caller still uses, or return a view of internal state? | The caller's value after the call |
| Is a `dict` or a `list` changed while it is iterated? | The error, or the skipped element |
| Does iteration order of a `set` decide an outcome, a hash or an output? | Two runs with another hash seed |
| What does a class attribute that is a list or a dict hold, shared by every instance? | Two instances, one change |

## Types

Hints are checked by a tool, never at run time.

| Ask | Evidence that settles it |
|---|---|
| Where does a value enter unchecked: a request body, a file, an environment variable, `json.loads`? Is it validated there, or only annotated? | The other shape, sent in |
| Does `Any`, a `cast` or `# type: ignore` silence the checker on a path that can fail? | The checker without the silencer |
| Is an `Optional` value used without a check? | The checker's report |
| Does the project's configuration of the checker skip the changed files? | The checker's own list of files |

## Concurrency

| Ask | Evidence that settles it |
|---|---|
| Does `async def` call anything that blocks: `time.sleep`, a synchronous client, file or DNS work, a long computation? | The step of the event loop that development mode reports; the lint rule |
| Is a task created and never awaited or kept, so that it can be collected or fail unseen? | The task, by line |
| Is cancellation swallowed, or a lock held across an `await`? | The cancelled request and what stays held |
| Is state shared by threads read and then written with a call between? Is a `dict` used as a lock-free cache with a check and then a set? | The stress run with a short switch interval |
| Does the code assume one thread at a time because of the interpreter's lock, on a build or a path where that does not hold: processes, a free-threaded build, native code that releases the lock? | The deployment, and what it shares |
| Is work handed to a pool without a bound, a time-out, or a way for errors to return? | The queue under load; the failure that nobody reads |

## Input that is interpreted

| Ask | Evidence that settles it |
|---|---|
| Does input reach `pickle`, `marshal`, `shelve`, `yaml.load` without the safe loader, `eval`, `exec`, a template compiled from input? | The value that runs code |
| Is a shell given a string built from input: `shell=True`, `os.system`? | The argument with `;` in it |
| Is a query built by formatting or concatenation? An ORM's raw call given input? | The value with a quote in it; the parameters passed apart from the text |
| Is a path joined from input and used without resolving it and checking its root? Is an archive extracted with the names it brings? | `../` in the name |
| Does the server fetch a URL a caller gives, follow its redirects, or parse XML with external entities? | The internal address |
| Is a regular expression applied to input that can make it backtrack? | The pattern timed on its worst input |
| Is a secret compared with `==`, generated with `random`, or logged? | `hmac.compare_digest`, `secrets`, and the search for where it is formatted |

## Frameworks

| Framework | Ask | Evidence that settles it |
|---|---|---|
| Django | Does a loop over a queryset run a query for each row? Is a queryset evaluated where a count or an existence check would do? | The number of queries for one request |
| Django | Does a migration lock a large table, drop what running code still reads, or fail to reverse? | The SQL of the migration; the order of deploy |
| Django | Is a view missing its permission check, or a queryset its filter by owner? Is `mark_safe` or `\|safe` given input? | The request as another user; the value with markup |
| FastAPI, Flask | Is a blocking call inside an `async` endpoint? Is a database session shared between requests? | The step that development mode reports while two requests run |
| FastAPI | Is every input a validated model, and does the response model keep internal fields out? | The request with an extra field; the response read in full |
| Any | Is debug mode, a default secret key or an open CORS policy reachable in production settings? | The setting, as deployed |

## Packaging and dependencies

| Ask | Evidence that settles it |
|---|---|
| Is every dependency pinned in a lock file that matches the project, with hashes? | The lock check |
| Does a new dependency run code at install or at import, and who publishes it? | Its build script and its top-level module |
| Does the supported range of Python match what the code uses? | The tests on the oldest version the project names |
| Does what is built contain what it should not: tests, fixtures, a local settings file? | The list of files in the built distribution |
