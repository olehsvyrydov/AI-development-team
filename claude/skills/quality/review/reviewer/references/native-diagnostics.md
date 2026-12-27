# Native Diagnostics — C, C++ and Rust at run time

The commands a review of native code reaches for, as they are typed. Run them on the scratch copy. The C and
C++ part needs gcc with the sanitizer libraries it ships; each command was run with gcc 13 before it was
written here. Rust's static pass is in `../../../../development/languages/rust/references/rust-review.md`; this
file adds what running the code shows. The last section lists what was not run.

## The compiler as a gate

```bash
gcc -std=c17 -O2 -Wall -Wextra -Wconversion -Wshadow -Wformat=2 -c work.c -o /dev/null
g++ -std=c++20 -O2 -Wall -Wextra -Wconversion -Wshadow -Wold-style-cast -Wnon-virtual-dtor -Woverloaded-virtual \
    -c work.cpp -o /dev/null
gcc -std=c17 -O1 -fanalyzer -c work.c -o /dev/null          # paths through one function: C only
```

Warnings need optimisation to see flow: at `-O2` gcc reports a pointer used after `free` and a copy that
writes one byte too many. `-Wconversion` reports a wider integer stored in a narrower one, `-Wformat=2` a
format string that is not a literal, `-Wnon-virtual-dtor` a base class deleted through a pointer. `-fanalyzer`
adds use after free and leaks with their CWE numbers.

## Memory errors and undefined behaviour

```bash
gcc -std=c17 -g -Og -U_FORTIFY_SOURCE -fno-omit-frame-pointer -fsanitize=address,undefined -o work.san work.c
./work.san                                   # and the test suite, built the same way
```

`g++ -std=c++20` takes the same flags, here and for the thread sanitizer below.

| Report | Means |
|---|---|
| `AddressSanitizer: heap-buffer-overflow` | a read or a write past an allocation, with the line and where it was allocated |
| `AddressSanitizer: heap-use-after-free` | memory used after it was released; in C++ also a reference kept across a container's growth |
| `AddressSanitizer: new-delete-type-mismatch` | an object deleted through a base without a virtual destructor |
| `runtime error: signed integer overflow` | undefined behaviour that the optimiser may build on |
| `LeakSanitizer: detected memory leaks` | what was never released, by allocation site |

`-U_FORTIFY_SOURCE` matters: where the distribution fortifies by default, a fortified `strcpy` ends the
program with "buffer overflow detected" and no line, before the sanitizer can report. A sanitizer finds only
what the run reaches: build the tests with it, and fuzz the parsers.

```bash
g++ -std=c++20 -g -O1 -D_GLIBCXX_ASSERTIONS -o work.assert work.cpp     # an index past the end aborts with its message
```

## Data races

```bash
gcc -std=c17 -g -O1 -fsanitize=thread -o work.tsan work.c
setarch "$(uname -m)" -R ./work.tsan
```

It reports `WARNING: ThreadSanitizer: data race` with the line of both accesses. The thread sanitizer cannot
be combined with the address sanitizer in one build. On a kernel that randomises addresses with many bits it
stops with "unexpected memory mapping": `setarch … -R` turns randomisation off for that one run.

## Coverage

```bash
gcc -std=c17 -O0 --coverage -o work.cov work.c && ./work.cov && gcov -b work.cov-work.gcda
```

`gcov -b` prints lines and branches executed for each file and writes `work.c.gcov` with a count beside every
line.

## A crash, with its stack

```bash
gdb -batch -ex run -ex bt --args ./work ARGUMENTS
```

## Hardening, read from the binary

What the build claims is checked on what it produced:

```bash
readelf -h app | grep 'Type:'                          # DYN: position independent; EXEC: fixed addresses
readelf -lW app | grep -E 'GNU_STACK|GNU_RELRO'        # GNU_STACK RW, never RWE; GNU_RELRO present
readelf -d app | grep -cE 'BIND_NOW|FLAGS.*NOW'        # above 0: relocations are resolved at start, then read-only
readelf -sW app | grep -c '__stack_chk_fail'           # above 0: the stack protector is in use
readelf -sW app | grep -E '__[a-z]+_chk' | grep -vc stack_chk      # above 0: calls are fortified
```

A binary built with `-no-pie -fno-stack-protector -z execstack` shows `EXEC`, `GNU_STACK RWE` and three zeros.
Distributions differ in their defaults, so a build that sets no flag may still be hardened on one machine and
not on another: the flags belong in the build files.

## Rust at run time

```bash
cargo test && cargo test --release           # arithmetic that overflows panics in a debug build and wraps in release
cargo tree -d                                # crates present in more than one version
cargo tree -i NAME                           # what brings a crate in
grep -A6 '^\[profile.release\]' Cargo.toml   # overflow-checks, panic, debug, lto as the release sets them
grep -rnE 'unsafe|extern "C"|#\[no_mangle\]' --include=*.rs src      # every boundary to check by hand
```

A test that passes in the debug profile and fails in release has found arithmetic that silently wraps for
users. Time as the input doubles, without a benchmark library:

```rust
use std::hint::black_box;
use std::time::Instant;

let input = items.clone();
let start = Instant::now();
black_box(operation(black_box(input)));       // black_box keeps the call from being optimised away
let micros = start.elapsed().as_micros();     // the best of five runs, in a --release build
```

A project with benchmarks runs `cargo bench`. A time that grows fourfold when the input doubles is quadratic.

## Not run here

These were not run for this reference, because the machine lacked them or they need a privilege. Check their
flags against the tool's own help.

| Tool | Command | Adds |
|---|---|---|
| clang-tidy | `clang-tidy -p build src/*.cpp -checks='bugprone-*,cert-*,clang-analyzer-*,cppcoreguidelines-*'` | checks of the C++ Core Guidelines and CERT rules, across functions |
| cppcheck | `cppcheck --enable=warning,performance,portability --inconclusive --error-exitcode=1 src` | a second analyser that needs no build |
| Valgrind | `valgrind --leak-check=full --error-exitcode=1 ./app` | memory errors in a binary that cannot be rebuilt with a sanitizer |
| perf | `perf record -g ./app && perf report --stdio` | where the time goes; needs `kernel.perf_event_paranoid` at 2 or lower |
| A fuzzer | clang's `-fsanitize=fuzzer,address`, AFL++, `cargo fuzz` | inputs no test wrote, for every parser of data from outside |
| Miri | `cargo +nightly miri test` | undefined behaviour in `unsafe` Rust |
| An interface checker | `abidiff old.so new.so`, `cargo semver-checks` | a change that breaks code compiled against the old version |
