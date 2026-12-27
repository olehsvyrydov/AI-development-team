# Review — Go

Questions for a change in Go, with the evidence that settles each. They add to the three general lenses what
is specific to the language. The commands are in `go-diagnostics.md`.

## First pass

Before reading the diff, run the project's own gates, then `go vet` and the tests with the race detector, and
staticcheck and govulncheck where they are at hand, as `go-diagnostics.md` types them. Advise the ones that are
missing. Record each with its version and result. What they report is a list of candidates.

## Goroutines and channels

| Ask | Evidence that settles it |
|---|---|
| For every `go` statement: what ends this goroutine, on success, on error and when the caller gives up? | The count of goroutines before and after; the stack in `[chan send]` in a dump |
| Does a goroutine send on a channel whose reader may have returned? Is the channel buffered for every sender, or is there a `select` with `ctx.Done()`? | The reader returning early, and the sender left behind |
| Is a `sync.WaitGroup` added to inside the goroutine it counts, or copied by value? Is a mutex copied? | `go vet`; the wait that returns too soon |
| Is a map, a slice or a field written by more than one goroutine without a lock, a channel or an atomic? | The race detector on a test that runs it on two goroutines |
| Does a loop start goroutines without a bound on how many run at once? | The count under the largest input |
| Is a lock held across a call that can block: I/O, a channel operation, a callback? | The call inside the locked section |
| Who closes the channel, and can it be closed twice or sent to after closing? | The panic, reproduced |

## Context and time-outs

| Ask | Evidence that settles it |
|---|---|
| Is the caller's `context.Context` passed down to every call that can wait, or replaced by `context.Background()`? | The request cancelled, and the work that carries on |
| Is the `cancel` of every `WithCancel` and `WithTimeout` called on every path? | `go vet`; the timer that stays |
| Does an `http.Client` have a time-out? Does a server set read, write and idle time-outs? | The peer that never answers |
| Is a response body closed and read to its end on every path? Are rows closed, and `rows.Err()` checked? | The connections in use after a hundred requests |
| Does a retry have a limit and a pause, and is the repeated call safe to repeat? | The call that fails forever |

## Errors

| Ask | Evidence that settles it |
|---|---|
| Is an error dropped with `_`, or checked after the value was already used? | The failure injected |
| Is an error wrapped with `%w` where a caller tests it, and compared with `errors.Is` and `errors.As`? | The caller's test against a wrapped error |
| Does a function return a typed nil pointer as an `error`, so that `err != nil` holds for no error? | The call, and the comparison |
| Does a deferred `Close` or `Commit` lose the error of a write? | The full disk; the failed commit |
| Is a panic used for an error the caller could handle, or recovered and swallowed? | The request that panics, and what the client receives |

## Values, slices and maps

| Ask | Evidence that settles it |
|---|---|
| Does `append` write into an array that another slice still shows? Is a sub-slice of a large buffer kept, holding all of it? | The two slices after the append; the memory held |
| Is a `defer` inside a loop, so that nothing is released until the function returns? | The files open at the thousandth iteration |
| Does the order of a map's keys decide an output, a hash or a test? | Two runs |
| Is a large struct copied in a loop or passed by value on a hot path? Does a method with a value receiver change its copy? | The benchmark; the unchanged value |
| Can a conversion between integer sizes, or a length taken from input, overflow or go negative? | The value at the boundary |
| Is the zero value of a new type usable, or does it need a constructor that callers can skip? | The zero value, used |

## Interfaces and packages

| Ask | Evidence that settles it |
|---|---|
| Is an interface declared by the package that uses it, with the few methods it needs? Or beside its one implementation? | The interface, its size and its users |
| Does the change widen what the package exports, or change a signature others compile against? | The exported names before and after |
| Does `init` do work that can fail, or a package keep state in a global that tests share? | The test run in another order |
| Does `unsafe`, cgo or a linker directive enter with the change, and who owns the memory across the boundary? | The pointer's lifetime on both sides |

## Input and the standard library

| Ask | Evidence that settles it |
|---|---|
| Is a query built with `fmt.Sprintf`, a command run through a shell, a path joined from input without `filepath.Clean` and a check of its root? | The value that changes the query, the command or the directory |
| Is HTML written with `text/template` where `html/template` escapes? | The value with markup |
| Is a body, a file or a decoded value read without a limit on its size? | The largest input, with memory in use |
| Is a random value for a token taken from `math/rand`? Is a secret compared with `==`? | `crypto/rand`, `subtle.ConstantTimeCompare` |
| Does JSON decoding accept fields the type does not have, or leave a missing field as a zero that means something? | The request with an extra field, and without a required one |

## Modules

| Ask | Evidence that settles it |
|---|---|
| Does `go.mod` gain a `replace`, a module at a branch or a commit, or a major version? | The line, and why |
| Does a new dependency bring many others, or code that runs in `init`? | `go mod why`, and its graph |
| Does a known vulnerability reach the code? | govulncheck, with the call it names |
