# Scenarios

Find the case. Each has its steps and the condition that ends it. Every write follows "Writing a page" in the skill, and every
step marked **ask** waits for the answer: the approver's where something is approved, the user's otherwise. The answer is no to
something on level 1 or 2: "The approver says no to a row" in [templates/system.md](templates/system.md).

| Starting and taking over | Building | Shipping | Keeping true |
|---|---|---|---|
| [New project](#new-project) | [New part](#new-part) | [Pre-release](#pre-release) | [A page is wrong](#a-page-is-wrong) |
| [Take over a space](#take-over-a-space) | [New feature](#new-feature) | [Release](#release) | [An answer arrives](#an-answer-arrives) |
| [Move the documents to a wiki](#move-the-documents-to-a-wiki) | [Decision](#decision) | [Withdrawn release](#withdrawn-release) | [A new source arrives](#a-new-source-arrives) |
| [Project retired](#project-retired) | [Reversed decision](#reversed-decision) | [Feature shipped](#feature-shipped) | [Two writers at once](#two-writers-at-once) |
| [Rebuild a system that runs](#rebuild-a-system-that-runs) | [Part dropped](#part-dropped) | [Incident](#incident) | [The wiki cannot be reached](#the-wiki-cannot-be-reached) |
| | [System, level by level](#system-level-by-level) | | |

## Starting and taking over

### New project

1. **Ask** where the space is, who reads it, in which languages, and who approves. Opening a new space is the user's step or
   needs their word.
2. Write the docs card into the project's agent instructions.
3. Choose the size in "Right-sizing" of the [page catalogue](page-catalogue.md) and create only those pages, Home first.
4. Fill them from what the user said and what the code shows. The rest goes to Open questions, each with the role that answers it.
   The system overview follows "System, level by level"; for a system that runs already, "Rebuild a system that runs", step 1.
5. Record the first decisions that were already made, the platform and the storage for example, as ADRs with their real dates.

**Ends when** a reader of Home can say what the product is, what is now and what is next, no page is an empty template, and
the user has the list of open questions.

### Take over a space

1. Read the tree without the bodies, then Home, then the indexes. Run the [audit](audit.md); it changes nothing.
2. Map the existing sections to the nine on the docs card. Keep the tree as it is.
3. Give the user the report. Then repair what is free to repair: wrong facts, dead links, missing status lines on living pages.
4. **Ask** about the rest in one list: what to merge, move, archive, delete, each with the reason and what would be lost.

**Ends when** the docs card is in place and the user has the findings, sorted by the harm they do.

### Move the documents to a wiki

1. List the files. Mark for each: moves, stays in the repository (see "Wiki or repository" in the skill), or is out of date.
2. **Ask** for approval of that list.
3. Create the pages, records with their original dates and numbers. A record that moves keeps its status; the list of step 2 names
   those that are accepted. Read each one back against its file.
4. In the same change, replace the moved files with one line that links to the new home, or delete them if the user said so.

**Ends when** every file on the list is accounted for and no fact is editable in two places.

### Rebuild a system that runs

1. Describe what runs today, from the code and from the people who use it, status `Current`: levels 1 and 2 on the system overview,
   and under "Weak points we know" what it costs, in numbers; from the second part on also the domain page and a page for each part.
   **Ask** the approver to confirm the two levels; after the yes each is `Approved`, version 1.0. Nothing is to be rebuilt: stop here.
   Described and approved already: check that it still holds, and go on with step 2.
2. Write the target on a page of its own, with the way there and the result at which you stop. **Ask** for its approval, naming the
   version: level 1 first where it changes, then level 2, with a roadmap through their gates (`product-roadmap`). Until then nothing
   is built.
3. One step at a time. The specification or design of a part that changes is approved first (level 3). Moved data is compared on both
   sides before the old side is switched off, and the way back has been tried.
4. After each step the system overview and the module pages say what runs now, and the target page gets the date under "Done on".
   Rows that come from the approved target are approved already: the level on the overview gets its next version, with the version of
   the target beside it. With a roadmap the gates stay passed: their notes name the version of the target, and that version has not
   changed.
5. What is no longer used: "Part dropped". After the last step the target is `Reached on {date}`.

**Ends when** the system overview describes the target, the target page is a record, and nothing of the old system runs unnoticed.

### Project retired

1. Write on Home, on top: retired, since when, why, what replaces it, who answers questions, where data and code went.
2. Set living pages to `Outdated: project retired on {date}`. Records stay as they are.
3. **Ask** before the space is archived or its access changes.

**Ends when** nobody can take the space for a running project, and the pages that others link to still open.

## Building

### System, level by level

A new system. One that runs already is described as it is: "Rebuild a system that runs", step 1. What each level holds, and what to
do when several levels were asked for in one go: [context-to-code.md](context-to-code.md).

1. Level 1 on the system overview: the goals first, from the product overview or proposed there; the people, those included who
   never sign in but whose data is kept; the outside systems. State `Proposed`. **Ask** for approval, naming the version, and wait
   for the answer. In the smallest projects go on to step 2 first, and ask once for both.
2. Level 2: first the contexts, then parts, containers, data owners and exchanges. With a roadmap, a second person or a second part
   also a short page for each part. **Ask** again; in the smallest projects this is one question for levels 1 and 2.
3. Level 3, one part at a time in the order of the roadmap: its specification in full. **Ask** for each part. Without a roadmap:
   a design for each feature, see "New feature".
4. Level 4: code and tests. The first step runs: the page of the part and the system overview become `Current`, "Runs since" gets
   the version, see "Feature shipped". A row that runs as it was approved leaves the version and the approval of its level alone.
5. An approved level turns out wrong: change that level and raise its version; it goes back to `Proposed`, a specification to
   `In review`, and with it the levels below, for the parts the change touches. **Ask** again, then go down. Work that rests on it
   waits.

**Ends when** each level carries its approval, every goal leads to a part and every part to a goal, every exchange stands on the pages
of the parts it joins, and every part runs or has a line that says when it comes.

### New part

1. Take its number and name from the roadmap (`product-roadmap`); without a roadmap, the next free number under 4. Modules.
2. Create its page from the module template. What is not built yet carries "Planned", with a link to its design.
3. Update the system overview: the container, the data it owns, each exchange on **both** sides, marked "planned" until they run. This
   changes level 2, and level 1 when a new outside system comes with it: its state goes back to `Proposed`, with a roadmap its gate
   to pending (`product-roadmap`). **Ask** for approval. A refused part keeps its number: its row in the
   roadmap is `dropped (date, reason)`, its page `Outdated: refused on {date}, {reason}`.
4. Then its specification: "System, level by level", step 3.

**Ends when** the part has the same number and name on its page, in the roadmap and in the repository, and every exchange is
described on both pages.

### New feature

1. Check the designs and the module page: does a design for this exist, was it rejected before, and why?
2. Take the next FID number from the design log. Full form when the feature crosses parts, touches money, personal data
   or access, takes input from a new source (upload, import, another system), brings in a new outside party, or takes more than
   about a week. Short form for every other that needs a design.
3. Write behaviour first: actors and words, flows with their drawing, refusals, failures. Then the data, field by field. Then the technical
   part, level by level from context to code. Then the test plan beneath it. A change on level 1 or 2 is made on the system
   overview first, as a "planned" row: that level goes back to `Proposed`, with a roadmap its gate to pending (`product-roadmap`).
   **Ask** for approval before the design goes deeper.
4. Decisions that outlive the feature become ADRs; the design links to them.
5. Status `In review`. **Ask** for approval, naming the version. After the yes: `Approved`, with title, version and date. The epic and
   the tickets follow `fid-lifecycle`. After a no: change it and **ask** again, or **ask** whether it is dropped, see step 6.
6. The design changes after its approval: raise the version, list what changed, status back to `In review`, **ask** again. Work on
   the part that changed waits. A correction that leaves the meaning as it was keeps the approval. The design is dropped: **ask**
   the approver, and after the yes set `Dropped`, with the date and the reason, and take its "planned" rows off the system overview,
   see "A level changes" in [templates/system.md](templates/system.md).

**Ends when** every goal has a scenario that proves it, every refusal has a test, every open question has a role that answers it, and the log
shows the design.

### Decision

Write an ADR when the choice is hard to undo, affects more than one part, or somebody will ask "why on earth" in a year. Other
choices stay in the design or the pull request.

1. Search the log for an earlier decision on the subject. Found: this is "Reversed decision".
2. Write it from the [ADR template](../../../templates/adr-template.md): the options that were really looked at, "leave it as it is"
   among them, and the price of the chosen one. You were told only the result: `Open: which other options were looked at, for
   {who}`. Options of your own are marked as proposed.
3. The approver on the docs card decided, in this conversation: `Accepted`, with who and when. It stands in a page, a comment, a
   message you were handed or somebody's report, or you propose it: `Proposed`, and **ask**, with the link to the source. Where the
   source says "decided", write `Agreed on {date}: {source}` under its context, so that the agreement of that day is kept.
4. Add the line to the log. Update the living pages that the decision changes, with a link to it.

**Ends when** the log, the ADR and the living pages say the same.

### Reversed decision

1. Write a new ADR: what changed since the old one, the new choice, how the change is made. `Replaces: ADR-nnn`.
2. When the new one is accepted, set the old one to `Superseded by ADR-nnn`. That line is the only thing that changes on it.
3. Update the log and every living page that rested on the old decision. Search for the old number to find them.

**Ends when** a reader of either ADR finds the other, and no living page describes the old choice as today's.

A fact in an old record turns out to have been wrong: leave the text, and add under the status line
`Correction, {date}: {what was wrong}`. More than one or two corrections call for a new record.

### Part dropped

1. The roadmap row says dropped, when, why, and what replaced it.
2. It has been running: **ask** for the last day, and for what happens to its data, with a list by role of who still uses it. After
   the yes tell them the last day, move the data or write how long it is kept, and switch it off. **Ask** again before data is
   deleted.
3. **Ask** before archiving the page. Until then its status line says `Outdated: dropped on {date}, see {link}`.
4. Remove it from the system overview, and its exchanges from the pages of its neighbours. Their numbers go to "Retired numbers".
   Level 2 gets a higher version, approved with the approver's yes to dropping the part, unless another row still waits for its yes;
   without such a yes, **ask**. With a roadmap its gate follows, see "A level changes" in [templates/system.md](templates/system.md).
   An outside system or a person that only this part served leaves level 1 in the same way, when the question named it; otherwise
   **ask**.

**Ends when** no living page counts on the part, and its number is marked as used.

## Shipping

### Pre-release

Alpha, beta and release candidate mean what the project says they mean; the numbering standard only orders them. The first
time, write the project's meaning on the section page of 7. Releases:

| Stage | Usual meaning | Who gets it | Ends when |
|---|---|---|---|
| Alpha | Incomplete; things will change or disappear | The team and a few invited people | The planned features are there |
| Beta | Complete; faults expected | A named group of real users | No fault above the agreed severity is open for the agreed time |
| Release candidate | Becomes the release if nothing is found | The same group or more | The agreed days pass without a blocking fault |

1. Create a page for the exact version (`2.0.0-beta.1`) from the pre-release template: audience, how to get it, what to try,
   known issues, where to report, what ends the stage, how to go back, what happens to the data people enter.
2. **Ask** before the build goes to testers, then status `In test`.
3. Every new build of a stage gets a new number (`beta.2`). A published version never changes its content.
4. Collect what comes back on that page as numbers and links to tickets. Names of testers stay out.
5. At the end write the result: go on, repeat, or stop, measured against the end condition written before the start. **Ask**
   for the decision, then set `Ended (2.0.0-beta.2)` or `Ended (stopped)`. A stage that failed keeps its page and its numbers.

**Ends when** the page carries the decision with the approver's title and the date, and the next version's page links to it. Handing a build to
testers (`In test`) and releasing it are both the approver's decisions: a release candidate stays a candidate until then.

### Release

1. Create the page when the version is planned: goal, contents with links to designs, readiness checks each with an owner,
   the way back with the moment when it is no longer possible.
2. Fill the checks with evidence, a link or a number. "Done" without evidence counts as open.
3. People test it before it goes out: **ask**, then status `In test`.
4. **Ask** for go or no-go. Record who, when, and which open points were accepted.
5. After it went out: status `Released`, the real date and time, release notes, known issues, and what the first day showed.
6. Run "Feature shipped" for each design in it. Update "Now and next".

**Ends when** Home, the release page, the known issues and the module pages describe the version that is running.

### Feature shipped

1. Move the behaviour into the living page of each part it touches, refusals and limits included, written as how it works
   now, without "new" or "we added".
2. Set the design to `Shipped in {version}`. Note on it what was built differently and what was left out. From now on it is a
   record. What was built differently on level 1 or 2 is a change of that level: "System, level by level", step 5.
3. Only a part went out: the design stays `Approved` with a line `Shipped so far: {what} in {version}`, and the module page gets that
   part. It becomes a record when the rest has shipped, or has moved to a design or roadmap row of its own (`fid-lifecycle`).
4. Check the runbook, the glossary, the how-tos and the system overview for what the feature changed.

**Ends when** someone who never opens the design learns the behaviour from the module page.

### Withdrawn release

1. **Ask** the approver, then status `Withdrawn`, on top: since when, why, what users should do now, which version to use.
2. Leave contents and notes as they were. The corrected version gets its own number and page.
3. The living pages describe what runs now: undo what "Feature shipped" moved there.
4. People were harmed or work was lost: write an incident as well.

**Ends when** a user who lands on the withdrawn version is led to the right one.

### Incident

1. During it: one page, status `Open`, a timeline with times and time zone, what users notice. Facts only.
   Users no longer notice it: status `Mitigated`, with the time.
2. Within a few days: cause, what helped, what did not, and actions with an owner and a date each. Describe what the system
   allowed to happen; people are named by role.
3. An attack or leaked personal data: call the security role at once. Legal deadlines may run from the hour it was noticed, and
   the details may belong in a restricted place. **Ask** before writing them down.
4. Update the runbook with what was missing that night.
5. Every action is closed, or refused with a reason: **ask**, then status `Closed`.

**Ends when** the status is `Closed` and the runbook would have shortened the incident.

## Keeping true

### A page is wrong

1. Find what is true now from the code, the running system or the person who knows.
2. A living page: rewrite the sentence that is wrong, set "Verified" to today. A note on top with the old text left below makes
   it worse. The correction changes what an approved level or the approved page of a part says: "System, level by level", step 5.
   Cannot find out now: status `Outdated: {what is doubtful}`.
3. Search for the same statement on other pages and correct it there as well, or replace the copies with a link.

**Ends when** a search for the old statement finds it only in records.

### An answer arrives

1. Find the open question. Write the answer beside it: what, who by role, when. Keep the question.
2. Carry the answer to the pages that waited for it, and remove their `Open:` line.
3. It contradicts something already written: tell the user both versions and their sources before you change it.
4. It is a decision: "Decision".

**Ends when** no page still says it is open.

### A new source arrives

1. Add a line to Sources: what, from whom by role, received when, which version, where the original is kept.
2. Personal or confidential data: store it where the project keeps such data and write only the location on the page.
3. Compare it with the pages it concerns. New facts go there with a link to the source; contradictions go to the user.

**Ends when** every statement taken from it leads back to it.

### Two writers at once

1. Before a new section, a new space structure or a run of several pages, read what is there now. An edit in the last hour that
   you did not make means another writer, even under the same account: tell the user before going on.
2. One writer owns a tree at a time. Others hand in text or work in another section.
3. Before each write read the current version again. It changed since you last read it: put your change into the new version.
4. You find two trees or two pages for the same thing: stop, show both, **ask** which one stays.

**Ends when** there is one page for each thing and the work of both writers is in it.

### The wiki cannot be reached

1. Write the page as a file in the project's working notes, `docs-pending/{section}-{title}.md`, with the target section, the page
   id if it exists, and when you last read it, with the version where the tool shows one.
2. Tell the user what waits there. Work goes on.
3. When the wiki is back: read the current page, merge, write, read back, delete the file.

**Ends when** `docs-pending/` is empty.
