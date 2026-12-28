# Templates: system overview, module, target, quality targets, personal data

## System overview

Levels 1 and 2 of [context-to-code.md](../context-to-code.md), on one page. A part of the template that does not apply goes away.

```markdown
# System overview

Status: Current · Owner: Architect · Verified: {date} against {version}

{What the system does and the two or three ideas its shape rests on.}

## Level 1: who uses it and what it meets
State: {Proposed or Approved}, version {1.0} · Approved by: {the approver, by title, date, or: not yet}

Goals it serves: {numbers and names, with a link to 1. Product}

### People
| Who | Goals | What they do here | What they never see |
|---|---|---|---|
| Customer | G1, G2 | Orders; sends goods back (planned) | Orders of others, internal notes |
| Recipient of a gift (never signs in) | G1 | Name and address are kept for the delivery | Everything else |

### Outside systems
| System | Goals | Comes in | Goes out | Through | When it is silent | Runs since |
|---|---|---|---|---|---|---|
| Payment provider | G1 | Paid or refused | Amount, order number | HTTPS, their API v3 | Orders wait as "unpaid", 24 hours at most | 1.0 |

{Context drawing}

## Level 2: what runs and what passes
State: {Proposed or Approved}, version {1.0} · Approved by: {the approver, by title, date, or: not yet}

### Containers
| No. | Container | Does | Must never | What prevents it | Built with | Runs since |
|---|---|---|---|---|---|---|
| C2 | Main application | Orders; returns (planned) | Open a file a customer sent | C3 opens it; C2 gets checked values only | {language, version} | 1.0 |

### Parts
| No. | Part | Question it answers | Goals | Runs in | Runs since | Page |
|---|---|---|---|---|---|---|
| 08 | Returns | May this come back, and what does the customer get? | G2 | C2 | planned | {link} |

### Exchanges
| No. | From → to | What passes, in which form | Kind | When it fails | Contract | Runs since |
|---|---|---|---|---|---|---|
| X3 | 08 Returns → 07 Orders | "Return accepted", JSON | Event, may arrive twice | Repeated for 24 hours, then an alert | {link} | planned |
| X4 | 08 Returns → 07 Orders | Order number; back come date and amount paid | Call inside C2 | The return is refused, "try again later" | {link} | planned |

{Container drawing}

### Who owns which data
| Data | Owner | Who else reads it, and how | Kept for |
|---|---|---|---|
| Order | 07 Orders | 08 Returns, through X4 (planned) | 7 years |

One owner for each row. Two parts that write the same data are a decision to be made, not a row.

### The main path, end to end
| Step | Who or what | When it fails, and who sees it | Undone by |
|---|---|---|---|
| 3. The money goes back (planned) | 08 Returns, payment provider | "Refund pending", tried for 24 hours, then on the list of the accounts team | Cannot be undone, so it comes last |

### Where a stranger is stopped
| Border | What is trusted | What stops an attack |
|---|---|---|
| A file a customer sends | Bytes only | Opened in C3, which has no way out and no access to orders |

### Sizes it is built for
| Need | Number | Source, or "assumed" |
|---|---|---|
| Orders on the busiest day | 2,000 | Sales report of {date} |

### Rules that hold everywhere
{login, access, errors, logging, time zones, money, languages: one line each, with a link to the decision}

### Deployment
{where it runs, in which regions, how a change gets there; details in 8. Operations}

### Weak points we know
| What | What it can do to us | What we plan |
|---|---|---|

Retired numbers: {C4 since 2.0.0, X7 since 2.1.0, or: none}
```

- **Two levels, two states.** Each level has its own version, and an approval or a gate names the version of the level. The status
  line on top speaks of the whole page: `Proposed` until both are approved, then `Approved`, and `Current` when the first row runs.
- **"Runs since"** holds the version, or "planned". A new row on a running system is "planned" too, and the page stays `Current`.
- **A level changes.** With a new or changed row the level goes back to `Proposed` with a higher version until the row is approved,
  and with a roadmap its gate goes to pending with that version. The same holds for a row that was built differently from what was
  approved, and for a correction that changes what a row means. A row whose part or design was dropped leaves the page and the
  drawing, and the level gets a higher version. The approver's yes to dropping it approves that version, unless another row still
  waits for its yes: then the level stays `Proposed`. With a roadmap its gate follows: recorded again with the new version and that
  yes, or left pending with the new version. A planned row that starts to run as it was approved, and a correction that leaves the
  meaning as it was, keep the version and the approval.
- **The approver says no to a row.** It can be changed and asked again with a higher version: until the yes the level stays
  `Proposed`. Otherwise:
  1. It leaves the page and the drawing, the domain page and the pages of the parts it joins, and a changed row goes back to its
     approved form. Rows of the level below that rest on it leave with it. With a roadmap the gate is `rejected` in a ticket that
     still builds it, and a yes to the rest of the level leaves it so.
  2. A row that says what runs, because it was built differently, corrected or described for the first time, stays as it is: the
     level stays `Proposed` until the system matches what was approved or the approver says yes.
  3. The level says again what its last approved version said: it takes back that version with its approval, and with a roadmap its
     gate takes back the entry it had. What was sent back only because of that row takes back its approval in the same way.
  4. The level says something else, because another row waits or has its yes already, one was dropped in the meantime, or no version
     was approved yet: it gets a higher version, stays `Proposed`, and you **ask**.
  5. The design or the page of the part, or where neither exists a decision with the status `Rejected`, keeps the no with the refused
     version, its date and reason. The number of that version is not used again.
- **Exchanges** join parts, containers, outside systems or people. The arrow starts at the side that begins the exchange, and what
  comes back stands in the same row. At level 1 they are named in words, at level 2 each gets a number.
  An exchange stands on the page of each part it joins. One that all parts use, signing in for example, stands on the page of the
  part that offers it, and the others name its number.
- **Numbers of what was removed** go to the last line, so that nobody hands them out again.

## Module

```markdown
# {No.} {Part}

Status: Current · Owner: {role} · Verified: {date} against {version}

{What this part does for whom, in two sentences. What it leaves to others, with links to them.}

## At a glance
| | |
|---|---|
| Question it answers | May this come back, and what does the customer get? |
| Goals | G2 |
| Runs in | C2 |
| Needs | 07 Orders |
| Is needed by | 11 Accounts |
| What proves that it works | A return without an order is refused; the same return twice pays once |

## What it does
{Each behaviour as it works today, in the words of the person who uses it. One heading each, so that a link can point to it.}

## What it refuses
| When | It answers | Because |
|---|---|---|
| A return without an order number | "We cannot find this order", nothing is stored | ADR-009 |

## What it must never do
| Never | What prevents it: name in the code, test |
|---|---|
| Pay back more than was paid | `RefundLimit`, test `refund_above_paid_is_refused` |

## Data it owns
| Data | Contains personal data | Kept for | Deleted how |
|---|---|---|---|

{Things and relations, when there is more than one: drawing or link to "Domain and contexts"}

## Exchanges
| No. | With | Gives / gets | When the other side fails |
|---|---|---|---|

{Drawing of the inside of this part, when it has more than two pieces}

## States and rules
{the life of its main object: state, what leads out of it, who may do it}

## Settings and limits
| Setting or limit | Value | What happens beyond it |
|---|---|---|

## Planned
| Step | What is built | What proves it | State, link |
|---|---|---|---|
| 08.2 | Returns of a part of an order | The rest of the order can still come back later | Approved, FID-014 |

## Known gaps
{what users may expect and does not work, with a link to the ticket or roadmap row}

## More
Code: {link} · Contract, API reference: {link} · Specification: {link} · Designs: {links} · Decisions: {links} · Runbook: {link}
```

The page describes what runs, and "Planned" holds what is agreed and not built.

**A part that is not built yet** has a short page from level 2 on: `Status: Proposed · Owner: Architect · Date: {date} · Version: 0.1`,
the first paragraph, "At a glance", what it must never do with the guard that is planned, data and exchanges. It is approved
together with level 2. Level 3 is its specification, a page beneath it with a status of its own; the steps of the specification then
fill "Planned". The rest is written when it runs.

## Target of a rebuilt system

```markdown
# Target: {what will be different}

Status: Proposed · Owner: Architect · Date: {date} · Version: 0.1

**Why:** {what today's system costs us, in numbers, with a link to the system overview; the goal}
**What stays as it is:** {…}

## What changes
| Today | Target | Because |
|---|---|---|

{Levels 1 and 2 of the target: the tables of the system overview, with the rows that differ. Drawing.}

## The way there
| Step | What moves | Both run until | How the data is moved and compared | Way back, and until when | Done when | Done on |
|---|---|---|---|---|---|---|

**We stop or turn back when:** {result, written before the first step}

## Approval
| Level | State, version | Approved by |
|---|---|---|
| 1. Context | {Proposed or Approved, version 1.0; or: unchanged} | {the approver, by title, date, or: not yet} |
| 2. Containers | {Proposed or Approved, version 1.0} | {the approver, by title, date, or: not yet} |
```

Each step can stay the last one for a while without harm. After the last step the status is `Reached on {date}`, and the page is a
record. Of the two pages only the system overview is ever `Current`.

## Quality targets

```markdown
# Quality targets

| Quality | Target | Where it matters | Measured by | Last value |
|---|---|---|---|---|
| Speed | 95 of 100 searches answer within 1 s | Search | {dashboard} | 0.7 s, {date} |
| Availability | {value over 30 days} | | | |
| Recovery | At most {time} of data lost, back within {time} | | Restore test | {date, result} |
| Access | {standard and level} | Every page a customer uses | | |
```

## Personal data

```markdown
# Personal data we hold

| Data | About whom | What for, on which ground | Where | Who can read it | Kept for | Passed to |
|---|---|---|---|---|---|---|

## When a person asks
{to see, correct or delete their data: who does it, how, within which time}

## When it leaks
{who is called first, what is written down, deadline for reporting: checked with the legal role on {date}}
```

This page describes the data and holds none of it.
