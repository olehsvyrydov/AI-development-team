# Templates: decision log, decision among many people

One decision, one page, from the [ADR template](../../../../templates/adr-template.md).

## Decision log

The section page of 6. Decisions.

```markdown
# 6. Decisions

Status: Current · Owner: Architect · Verified: {date}

A decision is written down when it is hard to undo, touches more than one part, or will be questioned later. An accepted one is
not rewritten: a new one replaces it.

| No. | Decision | Status | Date | Touches |
|---|---|---|---|---|
| ADR-009 | A return needs an order number | Accepted | 2026-03-02 | 07, 08 |
| ADR-007 | One database per module | Superseded by ADR-011 | 2026-01-15 | all |
```

## A decision that needs several people

When the choice belongs to a group, put this in front of the ADR and close it with the ADR.

```markdown
# Decide: {question, ending in a question mark}

Status: Proposed · Needed by: {date, and what stops without it}

| Role | Who |
|---|---|
| Prepares it | {one} |
| Decides | {one} |
| Is heard before | {…} |
| Is told after | {…} |

**What we know:** {facts with sources}
**What we do not know:** {…}

| | {Option A} | {Option B} | Leave it as it is |
|---|---|---|---|
| Gives us | | | |
| Costs us | | | |
| Can we undo it? | | | |

**Recommendation:** {one option, one reason}
**Decided:** {what, by whom, on which date} → ADR-{nnn}
```

## Small decisions

A choice that binds nobody after this week goes into the pull request, the ticket or the meeting notes. When it is quoted a second
time, it has become an ADR.
