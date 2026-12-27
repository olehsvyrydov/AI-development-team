# Templates: environments, runbook, incident, on-call

## Environments

```markdown
# Environments

Status: Current · Owner: DevOps · Verified: {date}

| Environment | For | Address | Version | Data | Deployed by | Secrets kept in |
|---|---|---|---|---|---|---|
| Production | Customers | {link} | {link to the release} | Real | {pipeline, after approval by …} | {name of the vault} |
| Test | Testers | {link} | {latest of main} | Invented | {pipeline, each merge} | {name of the vault} |

## Access
{who gets it, from whom, for how long}
```

## Runbook

One runbook for one alert or one task, titled with what the reader sees: "Orders are not being paid". The reader is awake for
five minutes and knows less than you.

```markdown
# {What is seen, or the task}

Status: Current · Owner: {role} · Last used or rehearsed: {date}, {by role}

**What people notice:** {…}  **How bad:** {who is hit, how long can it wait}

## First: make it stop
1. `{command or click}` → you should see {…}. If you see {…} in its place, go to step {n}.
2. …

## Find the cause
| You see | It is probably | Do |
|---|---|---|

## Is it over?
{the check that shows it, and how long to watch}

## Cannot be solved
Call {on-call page, next level} after {minutes}. Have ready: {…}

## Danger
{steps that lose data or cannot be undone, and who has to agree}
```

Each command has been run as it stands here. A runbook that nobody has used for half a year is rehearsed or marked `Outdated`.

## Incident

```markdown
# {date} {What people noticed}

Status: Open · Led by: {role} · Severity: {project's scale}

**In short:** {what happened, whom it hit, how long, what ended it}

| | |
|---|---|
| Began / noticed / contained / over | {times with time zone} |
| Noticed by | {alert, customer, chance} |
| Hit | {how many people, what they could not do} |
| Data | {lost, wrong or seen by others: yes, no, being checked} |

## Timeline
| Time | What happened, what we did |
|---|---|

## Why it happened
{The chain of causes, down to what in the system or in how we work let it through. "Somebody made a mistake" is where the
question starts.}

## What helped, what got in the way, where we were lucky

## What we change
| Action | Prevents, finds sooner, or limits | Who | By | Ticket |
|---|---|---|---|---|
```

An attack or a leak of personal data uses the report of the security skill, `secops-engineer/references/report-templates.md`,
which also covers the authorities. Keep the details where only those concerned can read them.

## On-call

```markdown
# On-call

| | |
|---|---|
| Hours | {…} |
| Rota and contacts | {link to the tool} |
| Answer within | {minutes, per severity} |
| Next level | {role, after how long} |
| May decide alone | {go back to the last version, switch off a feature} |
| Handover | {when, what is passed on} |
```
