# Review — C and C++

Questions for a change in C or C++, with the evidence that settles each. They add to the three general lenses
what is specific to these languages, where a defect is often undefined behaviour and shows as nothing until it
shows as a breach. The commands are in `native-diagnostics.md`. The sources to cite are the C++ Core Guidelines
and the SEI CERT C and C++ coding standards, and MISRA where the project claims it.

## First pass

Before reading the diff, run the project's own gates, then build the changed code with the review's warnings
and run its tests under the address and undefined-behaviour sanitizers, and under the thread sanitizer where
threads are involved, as `native-diagnostics.md` types them. Record the compiler, its version and each result.
A clean run covers only what the tests reach.

## Ownership and lifetime

| Ask | Evidence that settles it |
|---|---|
| For every pointer and reference that outlives the statement: who owns the object, and what ends its life? | The owner, named; the address sanitizer on the path that frees first |
| Is a reference, an iterator, a `string_view` or a `span` kept across a call that can move or free what it points to: a container that grows, a temporary, a returned local? | The growth between taking and using it; the sanitizer's use-after-free |
| Is every `new`, `malloc`, handle and lock released on every path, the error paths included? In C++, is it held by an object that releases it? | The early return; the leak report |
| Does a class that owns something define or delete its copy and its move, all of them? | The copy that frees twice |
| Is a base class deleted through a pointer without a virtual destructor? | The warning; the mismatch the sanitizer reports |
| Does a lambda capture by reference and run after its scope has ended? | The callback fired late |
| Is an object used after it was moved from? | The read, by line |

## Bounds and memory

| Ask | Evidence that settles it |
|---|---|
| For every index and every length: what proves it is inside the buffer? Is a size taken from input checked before it is used? | The largest and the negative value; the sanitizer's overflow report |
| Does a copy or a format write the terminator too? Are `strcpy`, `sprintf`, `gets` or an unbounded `scanf` used? | The input that exactly fills the buffer |
| Is memory read before it is written: a local, a struct with padding sent to a peer, a buffer partly filled? | The warning for an uninitialised value; the bytes on the wire |
| Is a size computed by a multiplication or an addition that can wrap before it reaches `malloc`? | The two factors at the boundary |
| Is `sizeof` taken of a pointer where the array was meant, or a count confused with a byte length? | The expression, by line |

## Integers and undefined behaviour

| Ask | Evidence that settles it |
|---|---|
| Can a signed addition, multiplication, negation or shift overflow? | The undefined-behaviour sanitizer at the boundary values |
| Is a signed value compared with an unsigned one, or a wider one stored in a narrower? | The conversion warning; `-1` compared with a size |
| Does code rely on behaviour the standard leaves undefined: a null pointer after a dereference, the order of evaluation of arguments, a type read through another type's pointer? | The same code at two optimisation levels |
| Is a `char` used as an index or passed to a character function where it can be negative? | A byte above 127 |

## Errors and exceptions

| Ask | Evidence that settles it |
|---|---|
| Is the result of every call that can fail read: allocation, I/O, a parse, a lock? | The failure injected |
| In C++, is each function safe when an exception passes through it: no leak, no half-changed object? | The throw from the middle |
| Does a destructor, a `noexcept` function or a callback from C code let an exception out? | The termination it causes |
| Is an error path tested at all? | Coverage of the branch |

## Concurrency

| Ask | Evidence that settles it |
|---|---|
| Is every variable shared between threads guarded by a lock or an atomic? | The thread sanitizer on a test that runs two threads |
| Are two locks taken in two orders? Is a lock held across a callback or a blocking call? | The two orders |
| Is an atomic used with a weaker ordering than the default, and what justifies it? | The reasoning, written beside it |
| Is a condition variable waited on without re-checking its condition? Is a signal handler doing more than setting a flag? | The spurious wake-up; the handler's calls |
| Is a static initialised by two threads, or read during shutdown? | The start and the exit under load |

## Input from outside

| Ask | Evidence that settles it |
|---|---|
| Does every parser of a file, a packet or an argument have a fuzz target? | The fuzzer run, and its corpus |
| Is a format string, a path, a command or a length taken from input? | The value with `%n`, `../`, `;` or a huge number |
| Is a secret compared with `memcmp`, left in freed memory, or removed by a `memset` the optimiser can drop? | A constant-time comparison; an explicit clearing call |

## Build and interface

| Ask | Evidence that settles it |
|---|---|
| Are the warnings a gate in the build, and the hardening flags set there and not left to a distribution's default? | The build files; the properties read from the binary |
| Do the tests run under sanitizers in the project's own checks? | The workflow |
| Does the change alter the layout or the signature of anything in a shipped header or library? | An interface checker on the two versions |
| Does a header include what it uses, and compile on its own? | The header compiled alone |
| Is a macro where a function, a constant or a template would do, with its arguments evaluated twice? | The call with a side effect |
