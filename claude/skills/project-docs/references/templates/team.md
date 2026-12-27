# Templates: how we work, onboarding, glossary, how-to, troubleshooting, research, sources, meeting, risks, questions

## How we work

```markdown
# How we work

Status: Current · Owner: Scrum master · Verified: {date}

| From | To | Who | What must be true |
|---|---|---|---|
| Idea | Design | Product owner | It serves a goal |
| Design | Work | The approver | Approved version, open questions answered |
| Work | Review | Developer | Tests pass, refusals included |
| Review | Released | The approver | Release checks have evidence |
| Released | Done | Developer | Module page, runbook and known issues say what runs |

## Where things live
{tickets, code, designs, decisions, files from the client: one line each}

## Rules of this space
{the docs card in words: who writes, who approves, which languages, who reads}
```

## Onboarding

```markdown
# Start here

**Day one:** you can {see the system running on your machine}. Steps: {…}, access from {role}.
**Week one:** you have {brought one small change to production}. Read before: Product overview, System overview, Glossary.
**Ask:** {who for what}
**What surprised others:** {…}
```

Each newcomer corrects this page in their first week. They are the only ones who still see the gaps.

## Glossary

```markdown
| Word | Means here | Does not mean | In the code |
|---|---|---|---|
| Return | Goods that came back and were checked | The customer's request: that is a "return request" | `Return` |
```

One word for one thing, on pages, on screens and in the code.

## How-to

```markdown
# {Do one thing: "Restore a backup"}

Status: Current · Owner: {role} · Verified: {date}, by doing it

**You need:** {access, tools, time}
1. {Step} → {what you see when it worked}

**Undo:** {…}  **It did not work:** {link to troubleshooting}
```

## Troubleshooting

```markdown
# {The symptom, with the exact message}

| Cause | How to tell | What to do |
|---|---|---|

Still there: {whom to ask, what to send}
```

## Research

```markdown
# {date} {The question}

Status: Open | Closed · Owner: {role} · Date: {date} · For: {the decision that waited for it}

**Answer:** {in two sentences, and how sure we are}
**Question and pass mark, written before the first run:** {for a trial: which result means yes, which means no}
**How we looked:** {sources, trials, numbers, what we did not look at}
**Checked against:** {a second source that does not copy the first, or: only one source}
**What we found:** {facts with their source, apart from what we conclude}
**What follows:** {ADR, design, ticket, or nothing, and why}
```

A rule that depends on data is tried on real data before it goes into a specification. The result is written down when it is "no" as
well: it saves the next person the same trial.

## Sources

```markdown
| No. | What | From (role) | Received | Version | Original kept in | Used on |
|---|---|---|---|---|---|---|
```

## Meeting

```markdown
# {date} {Subject}

Present: {roles} · Notes: {role}

**Decided:** {what, by whom} → {ADR or page that was changed}
**To do:** {what, who, by when} → {ticket}
**Open:** {question, who answers} → Open questions
```

What was decided moves to its own page on the same day. Notes are where it was said, not where it is looked up.

## Risks

```markdown
| No. | What could happen, because of what | Likely | Harm | First sign | What we do now | If it happens | Owner | Looked at |
|---|---|---|---|---|---|---|---|---|
```

A risk that happened becomes an incident or a task. One that cannot happen any more is closed with date and reason.

## Open questions

```markdown
| No. | Question | What waits for it | Who answers (role) | Since | Answer, date | Carried to |
|---|---|---|---|---|---|---|
```
