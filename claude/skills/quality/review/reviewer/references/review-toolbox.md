# Review Toolbox — which tool and which source answer which question

A tool earns its place in a review by answering a question of the **review plan** (`review-plan.md`) with
evidence. Choose by the question, then by what is at hand.

In the commands of these references a word in capitals stands for your value (`PID`, `NAME`, `DIR`), and the
`gh` client fills in `{owner}` and `{repo}` itself.

## At hand, and missing

**At hand** is what the review can use now, in this order:

1. **The project's own gates**: what its build and its workflow already run.
2. **What the machine has**: a program on the path, a library in a local dependency cache, a tool already in
   the cache of its runner, a container image already pulled of a tool that runs and ends.

Everything else is **missing**: a tool that would have to be fetched, and one that needs a server, an account
or a token, such as SonarQube or a hosted scanner, also where its image is already pulled. The review fetches
no tool and starts no server unasked: a missing tool is advised. Reading a standard or a manual on the web is
reading, and needs no asking.

The diagnostics references type commands that run a tool through `uvx`, `uv run --with`, `npx`, `go run` or
`npm install --no-save`. Each of these fetches a tool that is not there, so first learn whether it is:

- `uvx --offline TOOL --version` answers from uv's cache alone, and
  `uv run --offline --no-project --with TOOL TOOL --version` for a tool that runs on top of the project's
  environment. Without `--no-project` the probe writes the project's lock file and environment.
- `ls node_modules/.bin/TOOL` answers from the project. `npx --no-install TOOL --version` also answers from
  npx's own cache, where another package of the command's name may be the one that runs.
- `command -v TOOL` answers from the path. It is also the probe for a Go tool: `go run TOOL@latest` asks the
  module proxy on every run, so the module cache does not make the tool at hand.

A tool that its probe does not find is missing: advise it, and run its command once the requester agrees.

- A tool's report is a list of **candidates**. A candidate becomes a finding once it is reproduced or read in
  the code.
- Record the tool, its version and the command beside the result: the command and the result go into the
  review, the version into the reply.
- A tool that could not run goes under "Not checked" with what it would have settled.
- The project under review gets no plugin, dependency or configuration from the review. Tools run on a scratch
  copy, a library from the cache beside the artifact.

## Advised additions

A tool or a source is **advised** when it would settle a question of this review that nothing at hand settles.
Leave out a tool whose question the review does not ask. Each piece of advice says:

- what it would add to this review;
- what it takes to set up: a download, a server, a token, root;
- what it sends off the machine, such as the names of dependencies or the source itself;
- how to get it: its package name or project page. Give a command only when it suits this machine, with the
  package manager that is there and no root, and say that it has not been run.

The plan advises what the quick pass can already see. Advice that depends on a result, such as a profiler for
a measurement that missed its bound, is given with the toolkit advice at the end.

## Inventory

Read the build and workflow files **of the head**, which is seldom what is checked out. `HEAD` is set in the
same shell call, as in the quick pass; a head that the local repository lacks is fetched first with
`git fetch origin "pull/$N/head"`.

```bash
git ls-tree --name-only "$HEAD" | grep -E '^(build\.gradle.*|pom\.xml|package\.json|pyproject\.toml|requirements.*\.txt|go\.mod|Cargo\.toml|CMakeLists\.txt|Makefile|\.pre-commit-config\.yaml)$'
for f in $(git ls-tree -r --name-only "$HEAD" .github/workflows); do                      # triggers and steps
  echo "== $f"; git show "$HEAD:$f" | grep -nE '^on:|^  (push|pull_request|workflow_dispatch|schedule)|^\s*(- )?(run|uses):'
done
```

What a gate such as `check` runs is in the build scripts: read them at the head with `git show`.

```bash
for t in java javadoc jcmd jfr jdeps asprof mvn node npx python3 uv uvx go cargo rustc gcc g++ clang clang-tidy \
         cppcheck valgrind gdb cmake perf hyperfine k6 semgrep codeql gitleaks osv-scanner trivy grype syft \
         hadolint checkov actionlint zizmor lychee vale openspec sonar-scanner staticcheck govulncheck docker jq \
         gh glab; do
  printf '%-14s %s\n' "$t" "$(command -v "$t" || echo -)"
done

for g in org.openjdk.jmh org.pitest net.jqwik org.openjdk.jcstress com.github.spotbugs com.tngtech.archunit org.jacoco; do
  printf '%-22s %s\n' "$g" "$(ls -d ~/.m2/repository/$(echo $g | tr . /) ~/.gradle/caches/modules-2/files-2.1/$g 2>/dev/null | tr '\n' ' ')"
done                                                                                      # libraries in a local cache

docker images --format '{{.Repository}}:{{.Tag}}' 2>/dev/null |
  grep -iE 'trivy|gitleaks|sonar|semgrep|grype|syft|zap|hadolint|checkov|osv'             # images already pulled
```

## By question

**Is it fast enough?** Measure what the specification's budget names.

| Stack | Tools |
|---|---|
| JVM | JMH with `-prof gc` (time and bytes for each call) when its jars are in a local cache; otherwise a hand-written loop (`jvm-diagnostics.md`) |
| JS and TS | `vitest bench`, tinybench, mitata; a hand-written loop and the delay of the event loop (`node-diagnostics.md`) |
| Python | `python -m timeit` on two input sizes (`python-diagnostics.md`); pytest-benchmark, pyperf |
| Go | `go test -bench . -benchmem`, benchstat to compare two runs (`go-diagnostics.md`) |
| Rust | criterion, divan; a timed loop with `black_box` on two input sizes (`native-diagnostics.md`) |
| Any | hyperfine for a command; k6, wrk or vegeta for a service; `EXPLAIN (ANALYZE, BUFFERS)` for a query; Lighthouse for a page |

Worth advising when the change touches a path with a stated budget and only a hand-written loop is at hand.

**Where does the time go?**

| Stack | Tools |
|---|---|
| JVM | Flight Recorder read with `jfr view` or JDK Mission Control; async-profiler (`asprof`) for flame graphs of CPU, wall clock, allocation and locks |
| JS and TS | `node --cpu-prof`, read as `node-diagnostics.md` shows; clinic.js, 0x; the browser's performance panel |
| Python | `cProfile` with `pstats`, py-spy (`python-diagnostics.md`); scalene |
| Go | pprof on a benchmark's CPU profile (`go-diagnostics.md`) |
| Rust, C and C++ | cargo-flamegraph, samply, perf (`native-diagnostics.md`) |

Worth advising when a measurement misses its bound and reading does not say why.

**What does it allocate, and what does it keep?**

| Stack | Tools |
|---|---|
| JVM | the thread's allocated-bytes counter; Flight Recorder allocation views; `jcmd GC.class_histogram`; a heap dump read with Eclipse MAT; JOL for the layout of one object; native memory tracking; the GC log |
| JS and TS | `node --heap-prof`, what stays after a collection, heap snapshots (`node-diagnostics.md`); the browser's memory panel |
| Python | `tracemalloc` snapshots compared (`python-diagnostics.md`); memray |
| Go | pprof on a memory profile, by function and by line; escape analysis (`go-diagnostics.md`) |
| Rust, C and C++ | the address and leak sanitizers (`native-diagnostics.md`); heaptrack, valgrind massif, dhat |

**What is a running JVM doing?** `jcmd` and `jstat` answer from the command line what jconsole and VisualVM
show in a window, and Flight Recorder keeps the record. The commands are in `jvm-diagnostics.md`.

**Is it correct under concurrency?**

| Stack | Tools |
|---|---|
| JVM | jcstress for the memory model; Lincheck for linearisability; `jcmd Thread.print` names a deadlock; Flight Recorder views `contention-by-site` and `pinned-threads` |
| Go | `go test -race`; a count of goroutines before and after; the dump of a running process (`go-diagnostics.md`) |
| Python | no race detector: a stress run with a short switch interval (`python-diagnostics.md`) |
| Rust | loom, Miri, the thread sanitizer |
| C and C++ | the thread sanitizer (`native-diagnostics.md`) |

Worth advising when the change adds state shared between threads and its tests run on one thread.

**Do the tests notice a defect?**

| Evidence | JVM | JS and TS | Python | Go | Rust |
|---|---|---|---|---|---|
| Coverage for each class | JaCoCo | c8, istanbul | coverage.py | `go test -cover` | cargo-llvm-cov |
| Mutation | PIT | Stryker | mutmut, cosmic-ray | gremlins | cargo-mutants |
| Properties | jqwik | fast-check | Hypothesis | rapid | proptest |
| Fuzzing | Jazzer | jazzer.js | Atheris | `go test -fuzz` | cargo-fuzz |

Without a mutation tool, the script in `deep-review.md` mutates chosen lines by hand. A mutation tool is worth
advising when the change enforces refusals: it mutates every line, where the script mutates the chosen ones.

**Which defects can be found without running it?**

| Stack | Tools |
|---|---|
| JVM | SpotBugs with FindSecBugs, PMD, Error Prone, NullAway; detekt for Kotlin (`backend-review.md`) |
| JS and TS | `tsc --noEmit` with the strict flags, ESLint with the rules a review imposes (`node-diagnostics.md`, `frontend-review.md`) |
| Python | ruff with the review's rule sets, mypy or pyright, bandit (`python-diagnostics.md`, `python-review.md`) |
| Go | `go vet`, staticcheck, gosec (`go-diagnostics.md`, `go-review.md`) |
| Rust | clippy (`../../../../development/languages/rust/references/rust-review.md`); the tests in the release profile too (`native-diagnostics.md`) |
| C and C++ | the compiler's warnings and `-fanalyzer`, the sanitizers, clang-tidy, cppcheck (`native-diagnostics.md`, `c-cpp-review.md`) |
| SQL | squawk, sqlfluff (`../../../../development/languages/sql/references/sql-review.md`) |
| Any | Semgrep with a named rule set; CodeQL with its security suite; SonarQube, which needs a server and a token and also follows trends across changes |

**Is anything known to be vulnerable, leaked or badly licensed?**

| Question | Tools |
|---|---|
| A secret in the tree or its history | gitleaks, trufflehog |
| A dependency with a known vulnerability | OSV-Scanner, Trivy, Grype; `npm audit`, pip-audit, govulncheck, cargo-audit |
| What is inside the artifact | Syft, or the build's CycloneDX plugin, for a bill of materials |
| Licences | ScanCode, `reuse lint`, cargo-deny, license-checker |
| A container or its build file | Trivy, hadolint, dockle |
| Infrastructure as code | checkov, `trivy config`, kics |
| A workflow file | actionlint, zizmor |
| A running service | ZAP baseline scan; Schemathesis for an API with an OpenAPI description; testssl.sh |

A dependency scanner is worth advising when the change adds or updates a dependency, a secret scanner when it
adds configuration, fixtures or history from elsewhere: both answer what reading cannot. Depth is in
`../../../../operations/secops/secops-engineer/references/supply-chain-and-scanning.md`.

**Is the design sound, and does it stay so?**

| Question | Tools |
|---|---|
| Which way dependencies run, and cycles | ArchUnit; `jdeps` (`jvm-diagnostics.md`); dependency-cruiser, madge; import-linter; cargo-modules |
| Has the public interface changed incompatibly | japicmp, revapi; api-extractor; `cargo semver-checks`; oasdiff for OpenAPI; `buf breaking` for protobuf |
| Dead code | knip; vulture; staticcheck; cargo-machete |
| Duplication | PMD CPD, jscpd |
| Complexity of a unit | PMD metrics, lizard, radon, gocyclo |
| Where defects gather | the files that change most, read beside their complexity; the command is below |

```bash
git log --format= --name-only | sort | uniq -c | sort -rn | head -20      # the files that change most
```

**Does the documentation hold?** `javadoc -Xdoclint:all`, TypeDoc, rustdoc with `missing_docs`; doctests;
Spectral for an OpenAPI description; lychee for links; markdownlint and vale for prose.

**Can it be built again, by somebody else?** A clean clone with caches off; lock files and checksum
verification of dependencies; the wrapper's checksum; diffoscope on two builds; OpenSSF Scorecard for the
repository. The Java wiring is in `../../../../development/languages/java/references/build-and-quality-gates.md`.

**Is the specification sound?** `spec-review.md`.

## Sources

A dimension rests on a source as much as on a tool. Name the sources in the review plan, read each before
judging the dimension it grounds, and advise the ones that could not be read. `asking-for-knowledge.md` has
the order in which to look, the plugin's own knowledge by domain, and how to ask another agent.

| Dimension | Sources |
|---|---|
| Conformance | the specification, design, threat model and decision records the change is built to |
| A format or a protocol the change reads or writes | its standard: the RFC, the Unicode annex, the schema |
| Text that is compared or used as a key | Unicode normalisation (UAX #15) and confusables (UTS #39); the case-folding rules of the language |
| Concurrency | the memory model of the language; the thread-safety statement of every library type that is shared |
| Security | OWASP ASVS for the requirements of a level; the OWASP cheat sheet for the mechanism; the CWE entry for the weakness |
| Identity, sessions, keys | NIST SP 800-63 and SP 800-57; the standard of the token format |
| A library or a framework | its current documentation for the version in the lock file, read with the documentation lookup of the reviewer skill |
| Licensing | the licence texts and the SPDX list; the notices of the bundled files |
