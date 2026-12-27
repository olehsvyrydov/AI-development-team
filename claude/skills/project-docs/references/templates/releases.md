# Templates: section page, release, pre-release, notes, known issues

## Section page of 7. Releases

```markdown
# 7. Releases

Running now: {version}, since {date} · In test: {version} · Next: {version}

| Version | Kind | Status | Date | In one line |
|---|---|---|---|---|
| 2.0.0-beta.1 | Beta | In test | 2026-03-14 | Returns, for 20 invited customers |
| 1.9.2 | Release | Released | 2026-02-20 | Faster search |

## How we number and what the stages mean
{major.minor.patch: what each means here. alpha, beta, rc: who gets it, what may still change, when it ends.}
```

Order of versions: `2.0.0-alpha.1`, `2.0.0-alpha.2`, `2.0.0-beta.1`, `2.0.0-rc.1`, `2.0.0`. With the numbers after a dot,
`beta.11` comes after `beta.2`.

## Release

```markdown
# {version}

Status: Planned · Owner: Product owner · Planned for: {date or Open} · Released: —

**What it is for:** {one sentence}

## Contents
| What | Design | State |
|---|---|---|

Not in it, though expected: {…}

## Ready?
| Check | Evidence (link or number) | Who | State |
|---|---|---|---|
| Every scenario passes, refusals included | | Tester | |
| Review and security review done | | | |
| Speed and load within the quality targets | | | |
| Data conversion tried on a copy of real size | | | |
| **Way back tried out** | | | |
| Alerts and runbook in place | | | |
| Texts, help, notes, legal points | | | |
| Known issues accepted | | Product owner | |

## Going out
{steps, who does each, how long; in waves: which group, when the next one follows}

## Way back
We go back when: {signal and value}. How: {steps, how long}. No longer possible after: {moment, and why}.
What happens to data entered in the meantime: {…}

## Decision
{Go or no-go} by {who}, {date and time}. Open points accepted: {…}

## What happened (filled afterwards)
{when it went out, what the first day and week showed, measured against the goals of its designs}
```

The product owner skill has a longer readiness list and values for going back: `product-owner/references/release-and-specs.md`.

## Pre-release

```markdown
# {2.0.0-beta.1}

Status: Planned · Owner: Product owner · From: {date} · To: {date or condition}

{The first half is for the testers and can be handed out as it is. The second half is for the team.}

## For testers

| | |
|---|---|
| Stage | {alpha, beta, release candidate, in the sense of the section page} |
| Who gets it | {group and size, how they were chosen, what they agreed to} |
| How to get it | {link, invitation, setting}; back to the released version: {how} |
| Works | {…} |
| Does not work yet | {…} |
| May still change | {…} |
| Data | {test or real; what happens to it at the end of the stage; personal data: on which ground} |
| Support | {where, how fast, by whom} |

### Please try
1. {task in the tester's words}

### Known issues
| Issue | Who notices it | Way around | Ticket |
|---|---|---|---|

### Where to report
{channel}. Say: version, what you did, what you expected, what happened.

## For the team

**What we want to learn:** {the question this stage answers}

### Before it goes out
| Has to be settled | Who | State |
|---|---|---|
| {what is in it is built; data; access for testers; way back tried out; the approver's yes} | | |

### This stage is over when
- [ ] {for example: 15 of 20 testers finished a return without help}
- [ ] {no open fault that loses data or money for 7 days}
We stop and withdraw it when: {signal}

### What came back
| Date | Point | How many | What we do | Ticket |
|---|---|---|---|---|

### Result
{Go on to rc.1, repeat as beta.2, or stop}: {who, date, measured against the list above}
```

Testers appear as numbers and groups. Their names and contacts stay in the tool that invited them.

## Release notes

For users, one page or one entry per version, in the order in which they care.

```markdown
# What is new in {version}, {date}

**{What you can do now}.** {One or two sentences, where to find it.}

**Changed:** {what works differently, and what you have to do}
**Fixed:** {what you noticed before, in your words}
**Removed or going away:** {what, when, what to use in its place}
**Known issues:** {link}
```

What a user has to do comes first. Ticket numbers, module names and refactoring belong in the changelog in the repository.

## Known issues

```markdown
# Known issues

Status: Current · Owner: Tester · Verified: {date} against {version}

| Issue | Since | Who notices it, when | Way around | Fixed in | Ticket |
|---|---|---|---|---|---|
```

A fixed issue stays until the version with the fix is running everywhere, and then goes: the release notes have it.
