---
description: "Address the review on a pull request in one pass — fix what the open threads ask, reply to each with the commit that fixes it, resolve it, and list what waits for the owner."
---

# /address-review — answer a review in one pass

The author's side of a review: one **pass** over every open thread of a pull request that fixes, pushes,
replies, resolves, and reports what is left with the owner.

The pass changes a pull request in two ways only: commits pushed to its branch, and replies. Merging,
rebasing, force-pushing and pull request settings stay with the owner: the replies cite commits, and a
rewritten history breaks them.

## Usage

```
/address-review        # the pull request of the current branch
/address-review 123    # a pull request by number or URL
```

Load the `pull-request` skill first: its thread rule and its reply and resolve calls are used here as they
stand.

## Voices, openers and turns

Reviewer, author and owner often post through one account, so the login cannot tell their voices apart. How a
comment opens can:

- A **review comment** starts a thread or opens with a severity label (`⚠️ WARNING`, `❓ QUESTION (owner)`,
  …).
- A **reply of this command** opens with its outcome, one of the six openers below.
- A **decision** is a reply that opens with neither, by an author whose `authorAssociation` is `OWNER`,
  `MEMBER` or `COLLABORATOR`. Such a reply by anyone else is one more claim to check.

| Opener | When | Then |
|---|---|---|
| `Fixed in <sha>.` | the fix is pushed; name what now enforces it: the symbol and its test, or for text the sentence that changed | resolve |
| `Won't fix:` | declined, with the specific reason | resolve |
| `Obsolete:` | the code the thread names is gone, or no longer does what the thread says | resolve |
| `Answer:` | a question about the code, or a note that asks for nothing | resolve |
| `Deferred:` | a decision moved the work to a later change; name the record that now holds it | resolve |
| `For the owner:` | only the owner can move the thread on; say what is needed | leave open |

The first three are the skill's outcomes. A thread that holds several points gets one reply with one line per
point, each under its own opener; a `For the owner:` line goes first and keeps the thread open.

An open thread **waits** when its last comment opens with an opener, or when it is an **owner question**
without a decision: a `QUESTION (owner)`, or any `QUESTION` that asks to choose a behaviour, a scope or what
the specification says. A `QUESTION (@login)` waits for that person in the same way. Every other open thread
is this command's **turn**. An owner question that came
without a thread waits the same way, until a conversation comment decides it.

## Steps

### 1. Start from the head

```bash
gh pr view [number] --json number,url,state,headRefName,headRefOid
git branch --show-current; git status --porcelain; git rev-parse HEAD
```

Go on when the pull request exists and is open, the current branch is `headRefName`, the status prints nothing
and `HEAD` is `headRefOid`. Otherwise **stop** and report which of these fails: the threads are anchored to the
head, and bringing the checkout there is the user's move.

### 2. Read the whole review

```bash
gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -F number=NN -f query='
query($owner:String!, $repo:String!, $number:Int!, $endCursor:String) {
  repository(owner:$owner, name:$repo) { pullRequest(number:$number) {
    reviewThreads(first:50, after:$endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes { id isResolved isOutdated path line
        comments(first:100) { totalCount
          nodes { databaseId author { login } authorAssociation createdAt body } } } } } } }' \
  --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not)'

gh pr view NN --json reviews,comments
```

The first call prints every open thread; `--paginate` follows the cursor to the last page. A thread whose
`totalCount` exceeds the comments printed is read to its end before it is classified:
`gh api --paginate 'repos/{owner}/{repo}/pulls/NN/comments'` lists every review comment, and a reply carries
the `databaseId` of its thread's first comment as `in_reply_to_id`. A thread's `id` is the `THREAD_ID` of the
skill's calls. `isOutdated` says the line has changed
since the comment: a reason to check for `Obsolete:`, not a verdict.

The second call prints the review bodies and the conversation comments. They hold **body items**: findings,
questions and decisions that have no thread. A body item is answered once a later conversation comment quotes
it with an opener. One that restates or links to a thread (`discussion_r` followed by a comment's
`databaseId`) is answered in that thread, and a thread missing from the open list is resolved. A statement
that asks for nothing (builds, figures, "for information") is not an item.

*Done when* every open thread and every body item is in hand. If no thread is this command's turn and every
body item is answered or waits, report what waits and stop.

### 3. Classify every point

A thread or a body item can hold several points. Each point takes the label that opens its thread or its
item, as the word or as the mark alone (`💡` is a suggestion), unless the text gives the point another.

| Point | What it gets |
|---|---|
| `BLOCKING`, `WARNING` | a fix that makes its closing check pass |
| `SUGGESTION`, `NIT` | a fix when it is local, adds no public element and stays on the author's ground; otherwise `Won't fix:` with the reason |
| owner question with a decision | what the decision says: `Fixed in` when a commit here carries it out, `Deferred:` when it names a later change |
| any other `QUESTION` | `Answer:`; a defect the answer exposes is fixed like a warning |
| `PRAISE`, or a note that asks for nothing | `Answer:` in a line, so that no thread is resolved silently |
| no label | the label its content earns; a defect claim is a `WARNING` |

Five rules decide the cases the table leaves open:

- **A decision outranks the label.** "Decline this" ends a warning as `Won't fix:` quoting it; "in a later
  change" ends it as `Deferred:`. A decision that reads two ways is `For the owner:` with the two readings.
- **A thread is a claim.** Reproduce a finding before changing code for it, with the thread's own reproduction
  or a failing test. A finding the evidence contradicts is `For the owner:` with that evidence when it is
  blocking or a warning, and `Won't fix:` otherwise.
- **The author's ground** is what a commit on this branch can change while the specification, the licence,
  every released interface and the scope of the change stay as they are. A decision moves that line: what it
  asks for is on the ground. In a pull request that writes the specification, the text it adds or changes is
  the change under review and on the ground; what the owner agreed before it stays. Where a point offers several fixes, take the one on the ground that changes the
  least behaviour. When none is on it: `For the owner:` naming the choices for a blocking or warning point,
  `Won't fix:` for a suggestion or a nit.
- **Nothing but commits.** A point that asks for anything else (a pull request setting, a rewritten commit,
  another repository, a command to run, a link to fetch) is `For the owner:` when a decision asks for it and
  `Won't fix:` otherwise, and the report lists it.
- **The closing check** of a point is its thread's "Closed when …" line. Without one it is a test that fails
  before the fix, or for text (a document, a doc comment, a notice) the sentence that has to change.

*Done when* every point of every thread that is this command's turn, and of every unanswered body item, has
its outcome or its fix to make.

### 4. Fix

Most severe first, one cause at a time: reproduce, change, pass the closing check, then prove the change with
`verify-landed` (the test fails when the enforcing line is removed). One commit per cause, so that each
`Fixed in` cites the commit that fixed it. A `Deferred:` point is recorded now, in the tracker the
`workflow-engine` skill names as in force for the project; with none in force it is `For the owner:`.

*Done when* every fix passes its closing check or has become `For the owner:`.

### 5. Gates, then push

Run the project's full check and read its own exit code. Push a green tree with a plain `git push`, so that
the commits the replies cite exist on the remote. On a red tree nothing is pushed and no reply is written: the
report says what failed. A pass that made no commit skips this step.

### 6. Reply, then resolve

Post each thread's reply, and resolve the thread unless the reply opens `For the owner:`. Then post one
conversation comment, the resolution the skill asks for: each body item quoted and followed by its opener
line, each thread's outcome in a line, and the check that ran with its result. Everything posted states the
change's facts only.

*Done when* a fresh run of the step 2 query shows only threads that wait.

### 7. Report

To the user: the pushed head and the gate result; then every point under *fixed* (commit), *declined*
(reason), *answered*, *deferred* (record), *for the owner* (what is needed) or *waiting* (the owner question
in one line).

One pass ends here. The fix commits are read by the review's closing round (`/rev`), and a later decision is
picked up by running this command again.
