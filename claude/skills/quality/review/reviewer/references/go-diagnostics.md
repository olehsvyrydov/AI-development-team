# Go Diagnostics — commands for measuring a change

The commands a review of Go reaches for, as they are typed. Run them in the scratch copy of the change. The
first part needs the Go toolchain alone. The tools of the second run through `go run` at `@latest` or at a
pinned version, which adds nothing to the project and fetches what the module cache lacks; a tool that needs a
newer toolchain than the machine has makes `go` fetch that toolchain too. `@latest` asks the module proxy on
every run, also for a tool that is in the module cache, so the cache does not make these tools at hand. A tool
on the path (`command -v staticcheck govulncheck benchstat`) is run by its name, and one the project runs is
run as the project runs it. Any other is missing in the sense of `review-toolbox.md`: advise it, and run it
once the requester agrees. Each command was run on Go 1.22 before it was written here.

## Races and goroutines that never end

```bash
go vet ./...
go test -race -count=1 -shuffle=on ./...
```

The race detector reports `WARNING: DATA RACE` with the line of each access, for the races the tests reach:
code the tests never run on two goroutines stays unseen. `-shuffle=on` shows a test that depends on another's
leftovers. A goroutine that never ends is shown by counting before and after:

```go
before := runtime.NumGoroutine()
operation()
time.Sleep(50 * time.Millisecond)
if after := runtime.NumGoroutine(); after > before {
	t.Fatalf("%d goroutine(s) still running", after-before)
}
```

```bash
kill -QUIT PID          # a running process prints the stack of every goroutine and ends
```

In that dump a leaked goroutine waits forever in `[chan send]`, `[chan receive]` or `[select]`; the count of
one such stack growing with requests is the finding. A server that imports `net/http/pprof` answers without
ending: `/debug/pprof/goroutine?debug=1` gives the count of each stack, and `?debug=2` the same dump.

## Time and bytes for each call

```bash
go test -run '^$' -bench BenchmarkJoin -benchmem -count 6 . | tee new.txt
go run golang.org/x/perf/cmd/benchstat@latest old.txt new.txt
```

`-benchmem` adds bytes and allocations for each operation. `old.txt` is the first command run at the base
commit. With six runs or more of each, benchstat prints for every benchmark either the change with its
p value, such as `-42.80% (p=0.002 n=6)`, or `~ (p=0.721 n=8)` where the difference is within noise. Take the
two sets of runs one after the other on a quiet machine: a machine whose load changed between them shows a
difference on identical code.

## Where the time and the memory go

```bash
go test -run '^$' -bench BenchmarkJoin -cpuprofile cpu.out -memprofile mem.out .
go tool pprof -top -nodecount=10 cpu.out
go tool pprof -sample_index=alloc_space -top -nodecount=10 mem.out
go tool pprof -list 'sample.Join' mem.out        # the same figures beside each line of one function
```

`runtime.memmove` and the collector at the top of the CPU profile point to copying and allocation: the memory
profile then names the line.

```bash
go build -gcflags='-m' ./... 2>&1 | grep -E 'escapes to heap|moved to heap'      # what the compiler puts on the heap
GODEBUG=gctrace=1 ./app 2>&1 >/dev/null | grep -c '^gc '                         # how often the collector ran
```

## Fuzzing and coverage

```bash
go test -run '^$' -fuzz=FuzzParse -fuzztime=30s .
```

A crash is written to `testdata/fuzz/FuzzParse/` and from then on runs with the ordinary tests, so it is a
closing check as it stands.

```bash
go test -count=1 -coverprofile=cover.out ./... && go tool cover -func=cover.out
```

## Static checks a review imposes

```bash
go run honnef.co/go/tools/cmd/staticcheck@latest ./...
go run golang.org/x/vuln/cmd/govulncheck@latest ./...
```

staticcheck reports what `go vet` leaves: an unused function, a deprecated call, an error value that is never
read, a simpler form. govulncheck reports a known vulnerability only where the code reaches the affected
function, with the call (`main.go:10:46: main calls language.ParseAcceptLanguage`): that is the difference
from a scanner that reads the module list alone.

## Modules and the binary

```bash
go mod verify                               # the modules in the cache match go.sum
go mod why -m golang.org/x/text             # which import needs a module
cp go.mod go.mod.bak && go mod tidy && diff go.mod go.mod.bak      # tidy changes nothing, in the scratch copy
go version -m ./app                         # the toolchain, the modules and the flags a binary was built from
```

A `replace` directive that points outside the repository, and a module pinned to a branch, are read by hand in
`go.mod`.
