# Templates: functional design (FID), short form, design log

A design answers two questions in this order: what will a person be able to do, and what will the system refuse; then how it is
built. A reviewer who does not program can judge the first half,
sections 1 to 6: write it first and have it read before the second half is written.

## Full form

For a feature that crosses parts, touches money, personal data or access, takes new input, brings in a new outside party, or takes
more than about a week.

```markdown
# FID-{nnn} {Feature}

Status: Draft · Owner: {role} · Date: {date} · Version: 0.1 · Epic: {link} · Parts: {07 Orders, 08 Returns}

## 1. Why
{Who has the problem, how often, what it costs. The goal it serves, with a link. What tells us afterwards that it worked:
measure, today's value, target.}

## 2. What stays out
- {what a reader would expect here and will not find, and where it went}

## 3. Who
| Actor | Wants | May | May not |
|---|---|---|---|

## 4. What happens
### 4.1 {A person does something}
Before: {state}. Steps: {1, 2, 3, in the actor's words}. After: {state, what the person sees, what is stored}.

## 5. What it refuses, and what goes wrong
| No. | When | The system | The person sees | Stored |
|---|---|---|---|---|
| E1 | The order is older than 30 days | Refuses the return | "Returns are possible for 30 days", link to support | nothing |
| E2 | The payment provider does not answer | Keeps the return as "refund pending", tries for 24 h | "Refund on its way" | the return |

Go through: not allowed, not found, twice, too late, too many, half done, the other side is silent.

## 6. Rules and data
{states and what leads from one to the next; fields with limits; who owns the data; how long it is kept; personal data in it}

## 7. How it is built
{The approach in a few sentences. Then only what differs from how this system usually does things.}
| Part | Changes | Owns afterwards |
|---|---|---|

### Exchanges
| From → to | Content | Twice, late, out of order | Fails | Old and new version side by side |
|---|---|---|---|---|

### Options we looked at
| Option | For | Against | Chosen |
|---|---|---|---|
{A choice that outlives this feature becomes a decision of its own: link.}

## 8. Security and personal data
{new input, new access, new data, new outside party; the threat model if any of them applies; who reviewed it, when}

## 9. How we know it works
| Scenario | Given, when, then | Proves |
|---|---|---|
| S1 | … | 4.1 |
| S2 | … | E1 |

Every flow of 4 and every row of 5 has one. Test plan: {link to the page beneath this one}.

## 10. Going live
Switched on: {all at once, by group, by setting}. Data to convert: {…}. Way back: {how, until when}. We watch: {signal, value}.
**Stop condition**, written before the start: {result at which we take it back or give it up}.

## 11. Open questions
| Question | Who answers | Since | Answer |
|---|---|---|---|

## 12. Reviews and approval
| Version | Reviewed by (role) | Date | Result, conditions |
|---|---|---|---|

**Approved by the owner:** {person by title, version, date; until then: not yet}

## Tickets
| Ticket | What it covers | Status (the tracker is right) |
|---|---|---|

## 13. Delivered (filled at the end)
Shipped in {version} on {date}. Built differently: {…}. Left out, and where it went: {…}. Measure afterwards: {…}.
Living pages updated: {links}.
```

The epic, its tickets and when their list is updated follow `fid-lifecycle`.

## Short form

For every other feature.

```markdown
# FID-{nnn} {Feature}

Status: Draft · Owner: {role} · Date: {date} · Version: 0.1 · Part: {07 Orders}

**Why:** {problem, goal, measure: today's value, target}
**What stays out:** {…}
**What happens:** {steps, before and after}
**What it refuses, and what goes wrong:** {table: when, what the person sees, what is stored}
**How it is built:** {what changes; the option not taken, and why}
**How we know it works:** {scenarios, one for each flow and each refusal}
**Going live:** {way back; the result at which we take it back}
**Open questions:** {question, who, since when}
**Reviews and approval:** {role, version, date, result} · Approved by the owner: {who, when, version, or: not yet}
**Tickets:** {link, what it covers, status}
**Delivered:** {version, date, differences, living pages updated}
```

The labels are the headings of the full form, so that both are audited with the same list (`/verify`).

When a table of the short form outgrows ten rows, or a second part appears, change to the full form under the same number.

## Design log

The section page of 5. Designs.

```markdown
| No. | Design | Parts | Status | Since | Approved by |
|---|---|---|---|---|---|
| FID-012 | Returns | 07, 08 | Shipped in 2.4.0 | {date} | {the owner, by title} |
```

Dropped designs stay in the log with the reason: they answer the next person who has the same idea.
