# Templates: Home, product overview, goals, people, requirements

Replace everything in `{…}`. A part that does not apply goes away; a part that nobody can answer yet becomes an `Open:` line.

## Home

```markdown
# {Product}

Status: Current · Owner: Product owner · Verified: {date} against {version}

{What it is, for whom, and what they can do with it, in two sentences a customer would understand.}

## Now and next
| As of {date} | |
|---|---|
| Now | {one thing} |
| Next | {one thing} |
| Waiting for | {what we need, from whom, since when: "the approval of FID-012, from the approver, since 11 March"} |
| Running version | {version, link to its release page} |

## Where to find what
| You want to know | Look here |
|---|---|
| What it is for and what it is not | 1. Product |
| Where the work is going | 2. Roadmap |
| How it is built | 3. System, 4. Modules |
| What is being designed | 5. Designs |
| Why it is the way it is | 6. Decisions |
| What is in which version | 7. Releases |
| What to do when it breaks | 8. Operations |
| How we work, what a word means | 9. Team and knowledge |

Code: {link} · Tickets: {link} · Running system: {link}
```

Only sections that exist are listed. With a roadmap, "Now and next" is copied from its box in the same session, or Home links to it.

## Product overview, with goals and measures

```markdown
# Product overview

Status: Current · Owner: Product owner · Verified: {date} with {role}

{One paragraph: whose problem, what it costs them today, what changes with this product.}

## For whom
| Who | What they come to do | How they do it today |
|---|---|---|

## Goals
| No. | Goal | Measure | Today | Target | Read from |
|---|---|---|---|---|---|
| G1 | {result for a person or the business, not a feature} | {number} | {value, date} | {value, by when, or Open} | {report, query} |

## Not goals
- {something a reasonable person would expect and will not get, and why}

## Limits we were given
{law, contract, budget, platform, dates, each with its source}

## What it rests on
| Assumption | What happens if it is wrong | How and when we check |
|---|---|---|
```

Parts, designs and roadmap rows name the goal they serve by its number. A goal that is reached or dropped keeps its row, with the
date and the reason: its number is not handed out again. A goal without a measure is a wish: write the measure, or write
`Open: how do we see this?`.

## People and roles

```markdown
# People and roles

| Role | Decides | Is asked about | Reached through |
|---|---|---|---|
| {The approver on the docs card, by title} | Approves levels, designs, decisions and releases | Goals, priorities | {channel} |

## Outside parties
| Who | What we get, what we give | Agreement | Contact kept in |
|---|---|---|---|
```

## Requirements

For the product as a whole. The behaviour of one feature belongs in its design.

```markdown
# Requirements

| No. | A {who} can / the system must | Why (goal) | Priority | How we check | State, link |
|---|---|---|---|---|---|
| R-014 | A customer returns part of an order without calling | Fewer calls | Must | Scenario in FID-012 | Shipped in 2.4.0 |

## Quality
See "Quality targets" under 3. System.
```

Priorities: Must (without it there is no release), Should, Could, Not now. When all of them are Must, none has been set.
