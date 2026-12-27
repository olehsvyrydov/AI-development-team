# Templates: system overview, module, quality targets, personal data

## System overview

```markdown
# System overview

Status: Current · Owner: Architect · Verified: {date} against {version}

{What the system does and the two or three ideas its shape rests on.}

## Context: who and what is outside
| Who or what | Uses it for, gives, gets | Through | When it is not there |
|---|---|---|---|
| Payment provider | We send an amount, get an answer | HTTPS, their API v3 | Orders wait as "unpaid", 24 hours at most |

{Context diagram, and the same content in the table above.}

## Containers: what runs
| Container | Does | Built with | Module pages |
|---|---|---|---|

## Who owns which data
| Data | Owner | Who else reads it, and how | Kept for |
|---|---|---|---|
| Order | 07 Orders | 08 Returns, through its API | 7 years |

One owner for each row. Two parts that write the same data are a decision to be made, not a row.

## Exchanges
| From → to | What passes | Kind | When it fails | Described in |
|---|---|---|---|---|
| 08 Returns → 07 Orders | "Return accepted" | Event, may arrive twice | Repeated for 24 hours, then an alert | both module pages |

## Rules that hold everywhere
{login, access, errors, logging, time zones, money, languages: one line each, with a link to the decision}

## Deployment
{where it runs, in which regions, how a change gets there; details in 8. Operations}

## Weak points we know
| What | What it can do to us | What we plan |
|---|---|---|
```

Levels 1 and 2 of the C4 model are enough for most readers. How to draw them: the diagrams reference of the solution architect skill.

## Module

```markdown
# {No.} {Part}

Status: Current · Owner: {role} · Verified: {date} against {version}

{What this part does for whom, in two sentences. What it leaves to others, with links to them.}

## What it does
{Each behaviour as it works today, in the words of the person who uses it. One heading each, so that a link can point to it.}

## What it refuses
| When | It answers | Because |
|---|---|---|
| A return without an order number | "We cannot find this order", nothing is stored | ADR-009 |

## Data it owns
| Data | Contains personal data | Kept for | Deleted how |
|---|---|---|---|

## Exchanges
| With | Gives / gets | When the other side fails |
|---|---|---|

## States and rules
{the life of its main object: state, what leads out of it, who may do it}

## Settings and limits
| Setting or limit | Value | What happens beyond it |
|---|---|---|

## Known gaps
{what users may expect and does not work, with a link to the ticket or roadmap row}

## More
Code: {link} · API reference: {link} · Designs: {links} · Decisions: {links} · Runbook: {link}
```

The page describes what runs. What is agreed and not built stands under a heading "Planned" with a link to its design.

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
