# Lens — design

A pattern answers a **force**: something that varies, or something that must not be known. The review asks
two things of the design of a change. Where a force is present, is it answered? Where a pattern is present,
is its force?

## A smell, and what removes it

| What the code shows | What removes it | What that costs |
|---|---|---|
| A conditional on a kind, repeated in several places | A sealed type with one case for each kind and an exhaustive switch; a strategy when the behaviour is chosen at run time | One type for each case |
| Transitions of a state spread over conditionals | An explicit state machine: the states, and the moves allowed from each | A table to keep true |
| Construction with many optional or dependent parts | A builder that refuses an invalid combination | A second type to maintain |
| A primitive that carries a rule: an identifier, money, a range | A value type that enforces the rule where it is made | A conversion at each boundary |
| The model of an outside system used throughout | An adapter at the boundary that translates to the change's own terms | A mapping to keep in step |
| Two modules that change together for one reason | One module, or one that owns the rule and one that asks | A dependency made explicit |
| A caller that must do things in an order nobody states | One operation that does them, or a type that makes the wrong order impossible | Less freedom for the caller |
| A call to another system with no time-out, retry or limit | A time-out, a bounded retry with a pause, a breaker; idempotent operations | Failure modes to test |
| Data changed in two stores in one step | An outbox, or a saga with compensation | Eventual consistency to explain |

## A pattern, and the force it needs

| Pattern in the change | Its force is present when |
|---|---|
| An interface with one implementation | A second implementation exists or is specified, or a boundary must be faked in tests |
| A factory, a registry, a plugin point | What is created varies at run time or between installations |
| An event, an observer, a hook | The sender must not know the receivers; otherwise a call is clearer and can be followed |
| A layer that only forwards | It hides a decision or an outside system; otherwise it is one more place to change |
| A cache | A measurement shows the cost it removes, and the staleness is specified |
| A configuration option | Somebody needs both values; otherwise it is two behaviours to test |
| Generic code written before its second use | The second use exists |

A pattern without its force is unnecessary complexity: name the duplicate or the unused seam as the evidence.

## Module and interface

| Ask | Evidence that settles it |
|---|---|
| Is the module **deep**: much behind a small interface? Or does its interface repeat its implementation? | The public surface beside what it hides |
| What must a caller know to use it correctly that the types do not say: order, thread safety, units, ownership of what is passed in? | The first program a new user would write from the documentation, and where it went wrong |
| Which way do dependencies run, and is there a cycle? Does the policy depend on the mechanism, or the reverse? | The dependency tool's report; the architecture test shown to fail on an offender |
| Can a wrong value be built at all? An illegal state, a half-built object, a null that means something? | The constructor call that should not compile or should throw |
| Is one strategy for errors used throughout: what is thrown, what is returned, what is logged? | Two sites that handle the same failure in two ways |
| Is there one source for each truth: a default, a limit, a rule? | The two sites, side by side |

## Where to spend the review

What is costly to change after release gets the closest reading: the public interface, stored formats, wire
formats, identifiers, and the meaning of a setting. What is private and covered by tests can be improved
later, and a remark on it is a suggestion.
