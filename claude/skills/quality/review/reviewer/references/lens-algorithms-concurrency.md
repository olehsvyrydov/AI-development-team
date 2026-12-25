# Lens — algorithms and concurrency

Questions to put to code on a hot path, or on a path whose input somebody else controls. Each has the
evidence that settles it. A question with no evidence stays a candidate.

## Cost

| Ask | Evidence that settles it |
|---|---|
| For each loop: what is n, and what **bounds** it? A configured limit, the size of the request, data that grows with use? | The bound, named. A loop with none, on input from outside, is the finding |
| Which loops multiply? Entries × entries, statements × catalogue, rows × rows. | The product of the bounds, and a measurement at the largest input the limits accept |
| Where is a loop **hidden**? `contains` or `remove` on a list, string concatenation in a loop, a stream built for each element, a sort for each call, a query for each row, a regular expression compiled or backtracking for each item. | The call, with the size of what it scans |
| What is done on every call that could be done once? Parsing, compiling, building an index, reading configuration. | Time and bytes for each call while one unrelated variable grows; a figure that grows is the finding |
| Does the structure fit the access? Lookup by key in a list, repeated minimum without a heap, membership without a set, a range without an order. | The access pattern beside the structure, and the cost of each |
| Does the worst case differ from the usual one? Keys that collide, input that is already sorted, a pattern that backtracks, deep nesting. | The worst input built on purpose, and timed |
| How deep can recursion go on input from outside? | The depth limit and the input that reaches it |
| Does a cache key hold everything the value depends on? What bounds the cache, and what empties it? | Two requests that must differ and share a key; the entry count under distinct keys |

## Numbers

| Ask | Evidence that settles it |
|---|---|
| Can a size, an index, a sum or a midpoint overflow? Is a length in bytes compared with one in characters? | The values at the boundary, run |
| Is money or a rate held in binary floating point, or compared for equality? Which way does rounding go, and who says so? | The case where two orders of operation differ |
| Is a time compared across zones, across a clock change, or at the instant itself? | The test at the boundary: equal, one unit before, one after |
| Is a limit inclusive on both sides of the code that checks it? | The value exactly at the limit, through every check |

## State shared between threads

| Ask | Evidence that settles it |
|---|---|
| Which fields are reached from more than one thread? For each: who writes it, and what guards it (a lock, confinement to one thread, immutability, an atomic)? | The inventory, with the field that has no guard |
| Is anything checked and then acted on? `if absent then put`, read then write, size then index. | The two steps, and what another thread can do between them |
| Is an object visible to another thread before its constructor ends, or through a field that is neither final nor volatile? | The publication, by line |
| Are two locks ever taken in two orders? Is a callback or a call to foreign code made while a lock is held? | The two orders; the foreign call inside the guarded block |
| Does the code block where it must not: in an event loop, in a reactive chain, on a pinned virtual thread? | The blocking call and the thread it runs on |
| What bounds each queue and each pool? What happens when it is full? | The bound and the policy, or their absence |
| Does every wait have a time-out, and every retry a limit and a pause? Is the retried operation safe to repeat? | The call with no time-out; the retry that repeats a write |
| Do the tests ever run this code on two threads? | The test that does, or a stress run with a race detector |
