# Specification Review — a specification, or a change to one, answered with evidence

A specification is reviewed before anything is built to it, so its defects cost a sentence to fix. The review
asks one thing of every statement: **could two builders read it and build different things?** Reading produces
**candidates**, kept in a scratch note. A trace, a count or a walk-through turns a candidate into a finding, or
retires it; one that got neither stays "from reading only" and goes into the reply.

It applies to specification text wherever it is met: asked for by name, or found in the diff of a pull request
beside code. The examples use OpenSpec, where a capability holds requirements (`### Requirement:`) with
scenarios (`#### Scenario:`), and a change adds a proposal, a design, a threat model and a task list. Another
format has the same parts under other names.

## Steps

1. **Frame it.** What the specification is for, who builds to it, which parts are new or changed, and what it
   says it leaves out.

   ```bash
   openspec list --sort name                 # the changes, in build order; run where the openspec/ folder is
   openspec show CHANGE --json               # the requirements and scenarios of one change, as data
   ```

   A word in capitals stands for your value: the folder name of the change, a commit, a path. The design, the
   threat model and the tasks of a change are files in its folder. For a pull request, work on a copy of its
   head, so that the checkout stays as it is:
   `mkdir -p SCRATCH && git archive HEAD_SHA DIR | tar -x -C SCRATCH`. With no pull request, read what is
   checked out and name its commit, as `delivering-a-review.md` says.
   *Done when* you can list the documents, the changes in build order and the stated non-goals.
2. **Run the gates**: the format's own validation, and a link check where the build or the machine has one.

   ```bash
   openspec validate --all --strict
   ```

   *Done when* each gate has a result or is listed as not run. A gate with a command that fails ends the
   review with that as its finding. Rules the project states in prose for its documents have no command: they
   are checked with the dimensions and give ordinary findings.
3. **Read.** The documents under review in full. The glossary. The architecture or overview where a
   requirement or the design sends you. Of an earlier change, the sentences this one cites or amends, and
   around them what a dimension needs. A later change only to learn whether a gap is closed there.
   *Done when* the reply can say what was read in full, what in part, and what not at all.
4. **Extract the statements**, with a trace below where one exists and by reading otherwise: every
   requirement with its scenarios, every number and limit, every threat with the requirement it names, every
   task with its verification, and the terms the text uses that the glossary does not define.
   *Done when* each has a place a finding can cite.
5. **Answer the dimensions** below with the evidence named for each.
   *Done when* every candidate is confirmed with its evidence, refuted, or marked "from reading only".
6. **Deliver** as `delivering-a-review.md` says.

## The dimensions

| Dimension | Ask | Evidence that settles it |
|---|---|---|
| Testable | Does every requirement have a scenario whose outcome somebody outside can observe? | The requirements without a scenario; the scenarios whose THEN is internal state |
| Refusals | Does every "never", "refuses", "at most", "only" have a scenario of the refusal itself? | Each case a requirement refuses, beside the scenario that shows it |
| One reading | Walk a requirement through its own text as an implementer would. Where does the text leave the outcome open? What does a missing value mean? Which of two rules wins? | The walk-through, with the step at which two outcomes fit |
| Consistent | Does a term mean one thing? Does a number, a default or a limit read the same wherever it appears? Does a later change contradict an earlier one without amending it? | One table of the numbers and limits with each place they appear; the terms used and not defined |
| Complete | For each operation the requirements name: what happens on failure, at the limit, under concurrency, during an upgrade, when the feature is off? Who may perform it? | The operations beside these cases, with the cell that is empty |
| Fail direction | Where the text is silent, does the simplest implementation widen access, lose data or hide an error? | The silent case, with what the simplest implementation would do |
| Threats traced | Does every threat name a requirement that exists? Does every boundary where input arrives have a threat? Is every residual risk listed where the owner accepts risks? | The threats whose requirement is not found; the boundaries with no threat; the residual risks not listed |
| Tasks traced | Does every requirement have a task, and every task a verification that can fail? Does the failing test come before the code? | The requirements no task covers; the tasks without a check |
| Buildable in order | Does a task need something a later task or change builds? | The first task that cannot be done when its turn comes |
| Feasible | Can the riskiest claim be built? Take a budget or a condition the proposal itself calls decisive; failing that, the claim most other requirements rest on. | A prototype of that one claim, an hour's worth, or a measurement against the budget |
| Scope | Does the text require anything its goal does not need? Is a stated non-goal contradicted by a requirement? | The requirement beside the goal it serves, or none |
| Decisions | Does each decision name what was rejected, and why? | The decisions with no alternative stated |

**One reading** is where specifications fail most. A walk-through takes one situation through every sentence
that bears on it. Choose situations from the requirements that restrict (the refusals, the limits, the order
of rules): first those for which another requirement or document states a different case, then those whose
scenarios leave a case of the sentence unshown. Stop after three in a row that confirm nothing, or at ten in
an ordinary review; a deep review walks every requirement that restricts. Say how many were walked.

## A specification of a user interface or of an API

It is reviewed with the same dimensions. These rows are where such a text most often stays silent:

| Ask | Evidence that settles it |
|---|---|
| Does every screen and every request have its states: loading, empty, partial, failed, offline, signed out? | The screens beside the states, with the cell that is empty |
| Is the message for each invalid input and for each error of the API stated, with what the user can do next? | The errors the API can return beside the text that is shown |
| Is accessibility required in terms that can be tested: the level, keyboard operation, focus order, names, contrast? | The requirement, or its absence |
| What happens on a small screen, at twice the text size, with long text, in a right-to-left language, with a plural? | The rule for each |
| Does a budget for speed name its measure and its device? | The number, with its unit and where it is measured |
| Which data leaves for analytics or a third party, and under which consent? | The requirement beside each outgoing call |
| For an API: is every operation's failure, limit, paging, repeat-safety and authorisation stated? Is a change compatible with clients already released? | The description linted, and compared with the released one for breaking changes, with the tools of `review-toolbox.md` |
| For a mobile client: a permission refused, an app one release behind, a deep link? | The scenario for each |

For a screen, every row applies but the one that opens "For an API"; the last row applies when the screen runs
in a mobile client. For an API alone, that one row and the row on data that leaves.

## Mechanical traces

Run from the folder of the change. Each line stands alone, so that a shell which forgets variables between
commands gives the same answer.

```bash
echo "requirements: $(cat $(find . -name spec.md) | grep -c '^### Requirement:')  scenarios: $(cat $(find . -name spec.md) | grep -c '^#### Scenario:')"

# requirements without a scenario
awk 'FNR==1{if(r!=""&&!s)print f": "r; r=""} /^### Requirement:/{if(r!=""&&!s)print f": "r; r=$0; s=0; f=FILENAME}
     /^#### Scenario:/{s=1} END{if(r!=""&&!s)print f": "r}' $(find . -name spec.md)

# requirements whose first sentence has no binding word
awk '/^### Requirement:/{h=FILENAME": "$0; w=1; next} w && NF{ if ($0 !~ /(SHALL|MUST)/) print h; w=0 }' $(find . -name spec.md)

# words that can leave the outcome open; "may" as a permission is none
grep -rnwiE 'should|may|might|appropriate|reasonable|as needed|etc|quickly|user-friendly|TBD|TODO' $(find . -name spec.md)

# numbers and limits, to compare across the documents
grep -rnoiE '\b(default|at most|at least|more than|fewer than|up to|within|every)( of)? [0-9][0-9,.]*( ?[a-z%]+)?|\b[0-9][0-9,.]* ?(ms|seconds?|minutes?|hours?|days?|bytes|KB|MB|GB|%|characters|entries|values|levels)\b' .

# tasks that name no check
grep -nE '^- \[[ x]\]' tasks.md | grep -viE 'verify|proven by'

# threats whose requirement is found neither in this change nor in another: for a table whose fifth column
# reads "capability: Requirement name". The first line counts the rows the second one reads.
awk -F'|' 'NF>6 && $2 ~ /T-[0-9]+/' threat-model.md | wc -l
awk -F'|' 'NF>6 && $2 ~ /T-[0-9]+/ {print $6}' threat-model.md | tr ';' '\n' | sed -E 's/^ *[a-z-]+: *//; s/ *$//' | sort -u |
  while IFS= read -r req; do [ -z "$req" ] || grep -rqF "### Requirement: $req" .. || echo "missing: $req"; done
```

A trace that prints nothing has found nothing only if its count is not zero. The traces find candidates and
miss what is written otherwise: limits in words ("eight groups", "no more than"), settings whose unit is in
their name, a requirement of the same name in another capability. The other rows of the table are built by
reading.

## Findings on a specification

- **Addressee**, as `delivering-a-review.md` decides it. A specification changes only by its owner's
  agreement, so a sentence that is wrong today is a finding for the author, with "Needs the owner: …" as its
  last line when its repair changes what was agreed. Where nothing is wrong until somebody chooses between two
  behaviours, it is a `❓ QUESTION (owner)` that gives, for each, the sentence that would result and its cost.
- **Closing check** of a finding: the sentence as it should read, or the scenario to add.
- **Severity.**
  - Blocking: in the ordinary course, what the text says or leaves the simplest builder to do widens access,
    loses data or cannot be undone once released; or two builders would build differently and one of them
    does so.
  - Warning: two builders would build differently without that harm; the harm needs an act the text treats as
    a mistake of an operator; or a claim the text makes does not hold, such as a mitigation or a trace.
  - Suggestion: wording, order, a missing reason, two sentences of which one plainly wins.
- **Later rounds** follow the closing rounds of `deep-review.md`: the changed sentences and their neighbours,
  with the same budget.
