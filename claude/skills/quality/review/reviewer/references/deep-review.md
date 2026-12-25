# Deep Review — every dimension answered with evidence

A deep review answers a list of dimensions about one pull request, and each answer rests on **evidence**:
something observed by running the change. Reading produces **candidates**. A clean build, a **probe**, a
measurement or a mutation turns a candidate into a finding, or retires it.

An ordinary review round follows `process-and-style.md`. Decide how much review the change deserves with the
`review-tier` skill before starting this one: a deep review is the expensive shape, made **once** for a pull
request.
Every round after it is a **closing round** (last section), which keeps the review from looping.

## Steps

1. **Frame the change.** Read the title, the description, the commit list, the base branch, and every earlier
   review round with its replies. Confirm that the base is the branch the change must land on, and count the
   commits the target has that the head lacks. List each earlier finding beside the commit that fixed it:
   those commits get the deepest look.
   *Done when* you can state the base, the head commit, the size of the diff by directory, and the earlier
   findings with their fixes.

2. **Plan the review** with `review-plan.md`: the quick pass, the model and the effort this change deserves,
   what will be checked with which tool and source, and the advised additions. The plan only reads; the gates
   of the next step come before anything is spent on probes, measurements or agents.
   *Done when* the plan is shown and that reference says to go on.

3. **Run the free gates on a clean copy.** Clone the head commit into a scratch directory, leaving the user's
   checkout as it is. Run the project's full check with build caches off and read the tool's own exit code.
   When the target branch has moved, build the merge of head and target as well: that is what will land.
   *Done when* exit code, task and test counts and duration are recorded for each build. A red gate ends the
   review with that as its only finding.

4. **Extract the obligations.** Read every document the change is built to: specification, architecture,
   design, threat model, task list, project rules. Write down each **obligation**: a requirement, a negative
   criterion ("refuses", "never", "at most once"), an absolute stated in a design ("nothing is parsed per
   request"), a deviation the author declared.
   *Done when* every obligation has a name a finding can cite.

5. **Read all changed source in full**, the largest logical unit first, the tests after the code they prove.
   Record each candidate with `file:line` and its dimension. A cross-file consequence shows only to a reader
   who has the whole change in mind.
   *Done when* every changed source file outside the tests has been read end to end.

6. **Turn candidates into evidence**, dimension by dimension, with the table and the techniques below.
   *Done when* every candidate is confirmed with the output that confirms it, refuted, or marked
   "from reading only".

7. **Report** in the shape given below, then **hand off** when the findings are to reach the implementer.

## The dimensions

| Dimension | Ask | Evidence that settles it |
|---|---|---|
| Security gaps | What does the code believe from each party it takes input from, and what happens when that party is sloppy rather than hostile: two spellings of one name, another case, a missing value, an invisible character, an `Error` where an exception was expected? For each check, which effect fails open when the check is skipped? | A probe through the public interface that prints the wrong outcome |
| Performance where it matters | Which path does the specification call hot? What is done on every call that could be done once? Which loops multiply (entries × entries × catalogue)? What grows with data unrelated to the request? How often is the host's code called back? | Latency percentiles and bytes allocated per call, scaling one variable at a time; the worst input the configured limits admit |
| Memory | Bytes allocated per operation, retained size after a collection, values copied twice, structures built per call that only another feature reads | The thread's allocation counter; heap in use after a forced collection, before and after |
| Unnecessary complexity | Two sources of one truth, an abstraction with one user, a hand-written parser where the platform has one, a line no test notices the removal of | The duplicate sites side by side; a surviving mutant |
| Documentation of the interface | Where can a caller or an implementer of a port go wrong for want of a fact: thread safety, side effects, what escapes as an exception or an error, ordering, limits, what an implementation must guarantee? Does any sentence claim more than the code does? | The documentation tool's own run; a probe that contradicts a sentence |
| Usability | Write the first program a new user would write from the documentation alone. What surprised you? What do the three likeliest mistakes report? | The program and the messages it got |
| Configuration | Does every setting have a default, a range and a refusal for a bad value? Are unknown keys refused? Does the documented table match what the code reads? | A probe per claim the documentation makes about settings |
| Copyright and licence | Which file types does the header check read? Can the holder or the year change without editing build logic? Do third-party files keep their own notices? Does the notice match who can see the repository? Do published artifacts carry licence data? | The check's file list; the notice read against the third-party files present |
| Modularity | Which way do the dependencies run, and is there a cycle between packages? What is exported? What does the module system hide that the class path does not? | The architecture tests, each shown to fail on an offender |
| Conformance to the specification | For each obligation: which symbol enforces it and which test proves it? Is every declared deviation written into the specification as well? | The obligation list with a symbol and a test beside each |
| Tests | Coverage per class, the total hides a class at zero. Does each test fail when the line it proves is removed? Do generators reach the inputs the property claims, and does the property fail when it checked nothing? | Per-class coverage; **mutation**; counters that show non-vacuity |
| Buildability | Does a clean copy build with no cache? Does the merge with the target build? What must be on the machine that the build does not fetch? Which events run the checks, and did they run on what will be merged? | The clean builds of step 3; the workflow triggers |
| Runtime parameters | Only when the hot path allocates: throughput and time in collection under each collector at a small heap | The same loop run once per collector |

**Fail direction.** A missed allow narrows access; a missed deny, limit or restriction widens it. Spend the
evidence on the side that widens.

Three lenses hold the questions behind a row in full: `lens-security.md`, `lens-algorithms-concurrency.md`
and `lens-design.md`. `review-toolbox.md` names the tool and the source for each row, and
`jvm-diagnostics.md` has the commands for a JVM.

## Techniques

**Scratch copy.** Every build, probe and mutation runs in a clone under a temporary directory. Measure in one
copy and mutate in another, so a half-applied mutant never reaches a measurement.

**Probe.** A small program against the built artifact, through the public interface only. It prints what it
observed beside what was asked, and asserts nothing: a probe that throws on the first surprise hides the
second. One probe per trust boundary, one per sentence of the documentation you doubt.

**Differential probe.** Where two paths promise one answer (two entry points, with and without a cache, a
decision and its explanation, before and after a restart), give both the same inputs and print every
disagreement.

**Measurement.** Measure what the specification's budget names. Warm up for a few seconds, then time single
calls and report the median, the 95th and the 99th percentile with bytes allocated per call. Change one
variable per run: the number of records that have nothing to do with the request, the size of the catalogue,
the length of a list. A figure that grows with a variable the request does not depend on is the finding.
Build the worst input the configured limits accept and time that too. Run measurements while nothing else
uses the processors, and present them as one machine's orders of magnitude.

**Profile.** A sampling profile of the measured loop says where the time goes. Quote each method's share of
the samples beside the figure it explains.

**Prototype the fix to price it.** When a finding is a cost, apply the smallest change in the scratch copy,
then rerun the tests and the measurement. The figures price the change and the failing tests name what it
would break. Hand over the diff; the decision to make the change stays with the owner.

**Mutation.** Change one enforcing line and run the tests. Choose the lines the author's own proof left out:
each conjunct of a guard, each boundary (`<` against `<=`, a limit plus one), each catch that fails closed,
each call that normalises a name, each arm of a switch on a security path, and each defect an earlier round
fixed. A killed mutant names the test that noticed. A **survivor** is a finding either way: a missing test, or
a line that can be deleted. A mutant that does not compile is repaired, never counted.

```python
#!/usr/bin/env python3
"""mutate.py <scratch-copy> <compile command...> -- <test command...>

One mutant at a time. Prints KILLED, SURVIVED, NOBUILD or INVALID; each run's output is kept in <id>.log.
"""
import subprocess
import sys

MUTANTS = [  # (id, file, text found exactly once, replacement, what the mutant removes)
    ("M01", "src/main/java/app/Guard.java", "if (limit > max) {", "if (limit >= max) {",
     "a value of exactly the limit is refused"),
]

copy, rest = sys.argv[1], sys.argv[2:]
compile_command, test_command = rest[:rest.index("--")], rest[rest.index("--") + 1:]


def passes(command, log):
    return subprocess.run(command, cwd=copy, stdout=log, stderr=subprocess.STDOUT).returncode == 0


with open("baseline.log", "wb") as log:
    if not (passes(compile_command, log) and passes(test_command, log)):
        sys.exit("the copy is red before any mutant: see baseline.log")

for ident, path, old, new, removes in MUTANTS:
    file = f"{copy}/{path}"
    original = open(file).read()
    if original.count(old) != 1:
        print(ident, "INVALID", f"text found {original.count(old)} times", sep="\t")
        continue
    open(file, "w").write(original.replace(old, new))
    try:
        with open(f"{ident}.log", "wb") as log:
            if not passes(compile_command, log):
                state = "NOBUILD"
            else:
                state = "SURVIVED" if passes(test_command, log) else "KILLED"
        print(ident, state, removes, sep="\t", flush=True)
    finally:
        open(file, "w").write(original)
```

The compile command builds the main and the test sources without running a test, so that only a failing test
prints `KILLED`; its name is in `<id>.log`. Repair each `NOBUILD` and `INVALID` mutant and run it again.

**Named tests exist.** When a task list or a description names the test that proves each refusal, check
mechanically that every named class and method exists before trusting the table.

## The report

1. **Verdict** in one sentence, then the builds of step 3 with their exit codes.
2. **Confirmed by evidence**, most severe first: one finding per **cause**, its symptoms listed under it, so
   that one fix closes them together. Each finding states the severity label, what is wrong, `file:line`, who
   can trigger it in this change, the evidence (probe output, figures, the survivor's id), the smallest fix,
   and its **closing check**: the test that fails today, the figure with the bound it must meet, the mutant
   that must die, or the sentence that must change.
3. **Baseline**: a cost or a deviation the design declares and defers, with the measured figure the later
   change has to beat. A baseline asks for no fix now.
4. **From reading only**: candidates nothing was run for, said to be so.
5. **Sound**: what was attacked and held, with the numbers (mutants killed, coverage, properties checked).
6. **Questions for the owner**: where the specification is silent or the code is stricter than it. The
   implementer acts on a question once the owner has answered it.
7. **Not checked**, and why.
8. **Toolkit advice**, for the requester only: each tool or source that was missing, the most valuable first,
   in the shape `review-toolbox.md` gives a piece of advice.

Give the absolute paths of the scripts and logs so the owner can rerun them. Probes and harnesses stay in the
scratch directory; offer the ones worth keeping as tests.

## Hand-off

`delivering-a-review.md` says where every finding goes, whom it addresses and how the review is posted: one
review for each pull request, each finding and each question its own thread. A deep review adds three things:

- **Before posting**, confirm that the head is still the commit reviewed and run the probes against it again.
- **The body** carries the verdict, the builds, the baseline and which findings the closing round will track.
- **Every tracked finding** starts its closing check with **Closed when**, and a question that waits for the
  owner opens with `❓ QUESTION (owner)`: `/address-review`, the author's pass, leaves such a thread untouched
  until the owner has replied.

## Closing rounds

The deep pass is made once. A later round is a **closing round**, scoped as the `review-tier` skill scopes a
follow-up:

1. Run the free gates on the new head.
2. Run every closing check. A finding closes when its check passes.
3. Read the fix commits with their callers and callees.

**Tracked** by a closing round are the `BLOCKING` and `WARNING` findings, with the meaning the labels have
everywhere: a blocking finding closes only by its check passing; a warning also closes when the owner declines
it with a reason or a tracked item defers it. Suggestions, nits and questions are answered in their threads
and open no round.

**Admission.** A closing round admits a new finding in two cases: the defective line belongs to a fix commit,
or the finding is `BLOCKING`. Anything else noticed in code the round did not change is listed as a follow-up
for a later change and is left out of this round: the deep pass was the occasion to raise it.

**Budget.** Two closing rounds. A finding still open after the second, or a second round whose findings all
come from the first round's fixes, goes to the owner as a decision: accept, defer, or open the investigation
that `review-tier` prescribes for a churning loop.

*Done when* every tracked finding of the deep pass is closed and the gates are green on the head that will
merge.
