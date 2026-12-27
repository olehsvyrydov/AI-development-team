---
name: product-roadmap
description: "Keep one living roadmap that mirrors the solution, from context to code, with a gate per level and a box that says what is now and what is next. Load it when a product made of several parts gets a roadmap, when a part is added, split, replaced or dropped, before work on a deeper level starts, when the user asks where the work stands or what comes next, and when a session that worked on a part ends."
---

# Product roadmap — the map mirrors the solution

One product, one map. The test of the map: a person who has read nothing else can say what is being done now, what comes
next, and who is waited for.

A single change to one part does not need this skill; `workflow-engine` right-sizes that. Reach for it when the product has
parts that are designed one after another.

## Four levels, one gate each

The levels are those of the C4 model. A part goes down one level at a time, and each result is recorded in the map before the
next level starts.

| Level | The question it answers | Complete when | Gate |
|---|---|---|---|
| 1. Context | Who uses the system, which outside systems it meets, which goals it serves | Every user and every outside system has a goal and a named exchange | `CONTEXT_APPROVED` |
| 2. Containers | What runs, who owns which data, what passes between the parts | Every exchange stands on both sides it joins, with what happens when it fails; every piece of data has one owner; every part has a row in the map | `CONTAINERS_APPROVED` |
| 3. Components | How one part works in full: use cases, refusals, test scenarios | Every use case has scenarios, the negative ones included; no part of the behaviour is left as "first version only" | `SPEC_APPROVED`, one per part |
| 4. Code | Does it do what level 3 says | The gates of the change itself | `CODE_REVIEWED`, `VERIFIED` |

- The first three are approved by the approver on the project's docs card (`project-docs`), and where there is no card by the
  user. You work with somebody else: ask them to get the approver's yes, and wait. Record what was approved: the part, the version
  or commit, the date.
- **An approval covers one version.** Whoever changes what was approved sets that level's gate back to `pending` in the same
  change, and with it the gates of the levels below for every part the change touches: in the ledger entry of each open ticket
  that carries them, with the part and the new version in `note`, and in the rows of the map. Work then goes down again from the
  changed level. Only a correction that leaves the meaning as it was, such as spelling or a moved link, keeps the approval.
- A **trial** may run at any level when a question can only be settled by running something. It is thrown away, its question
  and its pass mark are written before the first run, and its row says "trial".

## The map

Two views and a box. Layout and an example: [references/map-template.md](references/map-template.md).

- **Now and next**, on top, dated: what is being done, what comes after it, what follows, and who is waited for since when.
- **Strategic map**: goals, the stages that reach them, and one measure for each stage. No tasks.
- **Project map**: one row for each part and level: number, part, goal, state, what it rests on, what proves it is done, link.

Every part, specification and package of code carries the same number and name in the map, in its own page and in
the repository. That sameness is the mirror. Containers have numbers of their own on the system overview.

## A living map

| The solution changes | The map changes in the same session |
|---|---|
| A part is added | A new row with the next free number, its goal and its level |
| A part is split | The old row says which rows it became; they get new numbers |
| A part is replaced or dropped | The row stays, with the date, the reason and what replaced it |
| A trial or a measure contradicts the order | The order changes, and the row names the evidence |

Numbers are never used twice. A row is retired, not deleted.

**"Later" is a row.** Anything put off gets one: what, why, where it is described in full, and what brings it back. An
intention that lives only in a conversation is lost with the conversation.

## What a row rests on

- **Goal**: the business result above it. A row without one leaves the map.
- **Evidence**: a source, a trial or a decision with its date. "Assumed" is an honest entry; an empty cell is not.
- **Proof**: what will show that it is done, named before the work starts.

A rule that depends on data is tried on real data before it is written into a specification. A date appears only where a trial or
finished work supports it; otherwise the order stands alone.

## Every session

1. **Start** by reading the box and the row of the part. When the work asked for is not in the box, say so and ask whether the
   order changes.
2. **Cross a level** only through its gate, and only when the version it names is the version at hand. Unmet: stop, name the
   gate, say what waits for the approver's yes.
3. **End** by updating the row and the box, then tell the user in two lines what is now, what is next, and what waits for them.

## Before the map is shown

- [ ] The box names one thing as "now" and one as "next", with today's date.
- [ ] Every part of the approved containers has a row, and every row a part, a goal and evidence.
- [ ] Every link opens the page or specification with the same number.
- [ ] Each exchange between parts is found on both of their pages.
- [ ] Versions in several languages hold the same rows.
- [ ] Everything called "later" anywhere in the product's documents has a row.

The pages the map links to, their places and templates, belong to `project-docs`; what each level holds and how parts are found is
in its `references/context-to-code.md`. Bookkeeping of single tickets under a part belongs to `fid-lifecycle`; the map links to the epic and leaves the status of the
tickets to the tracker.
