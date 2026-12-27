# Templates: functional design (FID), short form, design log

A design answers two questions in this order: what will a person be able to do, and what will the system refuse; then how it is
built. A reviewer who does not program can judge the first half,
sections 1 to 6: write it first and have it read before the second half is written.

**How long.** A design is long enough when a reader can say how the feature works, from who uses it down to each field it stores,
without asking anyone. New data of any kind is described in every design, in the short form too. When and in which order things are
built stands in the roadmap, and a choice that outlives the feature in a decision (ADR): the design links to both.

**Drawings** stand beside the words, never in place of them. What to draw and where the source lives: [context-to-code.md](../context-to-code.md).

## Full form

For a feature that crosses parts, touches money, personal data or access, takes input from a new source (upload, import, another
system), brings in a new outside party, or takes more than about a week.

```markdown
# FID-{nnn} {Feature}

Status: Draft · Owner: {role} · Date: {date} · Version: 0.1 · Epic: {link} · Parts: {07 Orders, 08 Returns}

## 1. Why
{Who has the problem, how often, what it costs. The goal it serves, by its number, with a link. What tells us afterwards that it worked:
measure, today's value, target.}

## 2. What stays out
- {what a reader would expect here and will not find, and where it went}

## 3. Who, and words
| Actor | Wants | May | May not |
|---|---|---|---|

Words this feature brings in or uses in a special sense: {word: meaning here; into the glossary when the feature ships}

## 4. What happens
### 4.1 {A person does something}
Before: {state}. Steps: {1, 2, 3, in the actor's words}. After: {state, what the person sees, what is stored}.

{Drawing of the flow: who does what in which order, the ways it can fail included}

## 5. What it refuses, and what goes wrong
| No. | When | The system | The person sees | Stored |
|---|---|---|---|---|
| E1 | The order is older than 30 days | Refuses the return | "Returns are possible for 30 days", link to support | nothing |
| E2 | The payment provider does not answer | Keeps the return as "refund pending", tries for 24 h | "Refund on its way" | the return |

Go through: not allowed, not found, twice, too late, too many, half done, the other side is silent.

## 6. Rules and data
{the rules that always hold; the states and what leads from one to the next; then each new or changed field, or "no new data"}

| Thing | Field | Type and limits | Required | Owner | Kept for | Personal data |
|---|---|---|---|---|---|---|
| Return | reason | one of: damaged, wrong item, other | yes | 08 Returns | 7 years | indirect: the return leads to a customer |

{Drawing of the things and how they belong together, when there is more than one; drawing of the states, when there are more than two}

## 7. How it is built
{The approach in a few sentences. Then level by level, from big to small, what changes; a level that stays as it is says so.}

| Level | What changes |
|---|---|
| 1. Context | {new people, outside systems, goals} |
| 2. Containers | {programs, stores, parts and what each owns afterwards} |
| 3. Components | {the pieces inside each part that changes, and what each is for} |
| 4. Code | {where in the repository, contracts and data migrations; only what the other levels do not tell} |

{Drawing of each level from 1 to 3 that changes and has more than two boxes}

### Exchanges
| From → to | Content | Twice, late, out of order | Fails | Undone by | Old and new version side by side |
|---|---|---|---|---|---|

### Options we looked at
| Option | For | Against | Chosen |
|---|---|---|---|
{A choice that outlives this feature becomes a decision of its own: link.}

## 8. Security and personal data
{input from a new source, new access, new personal data, new outside party; the threat model if any of them applies; who reviewed it, when}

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

**Approved by:** {person by title, version, date; until then: not yet}

## Tickets
| Ticket | What it covers | Status (the tracker is right) |
|---|---|---|

## 13. Delivered (filled at the end)
Shipped in {version} on {date}. Built differently: {…}. Left out, and where it went: {…}. Measure afterwards: {…}.
Living pages updated: {links}.
```

The epic, its tickets and when their list is updated follow `fid-lifecycle`.

## Specification of a part

Level 3 of a product with a roadmap, for one part. Sections 3 to 9, 11 and 12 of the full form, under the same status line, for
everything the part will do; why and what stays out stand on the pages above it, going live on the page of its release. Then its steps, which fill "Planned"
on the page of the part. Their dates stay in the roadmap.

```markdown
## Steps
| Step | What is built | What proves it |
|---|---|---|
| 08.1 | A whole order comes back | A return without an order is refused |
```

## Short form

For every other feature that needs a design; which ones do, says the [page catalogue](../page-catalogue.md).

```markdown
# FID-{nnn} {Feature}

Status: Draft · Owner: {role} · Date: {date} · Version: 0.1 · Part: {07 Orders}

**Why:** {problem, goal by its number, measure: today's value, target}
**What stays out:** {…}
**Who, and words:** {actors, what they may and may not; words used in a special sense}
**What happens:** {steps, before and after; a drawing when somebody can choose or something can fail on the way}
**What it refuses, and what goes wrong:** {table: when, what the person sees, what is stored}
**Rules and data:** {rules and states; for each new or changed field: type and limits, required or not, owner, kept for, personal data: none; or "no new data"; a drawing when there is more than one thing or more than two states}
**How it is built:** {what changes in context, containers, components and code, or "as it is"; for each exchange: what happens when it fails or comes twice, and what undoes it when data in several parts changes; a drawing of a level from 1 to 3 that changes and has more than two boxes; the option not taken, and why}
**How we know it works:** {scenarios, one for each flow and each refusal}
**Going live:** {way back; the result at which we take it back}
**Open questions:** {question, who, since when}
**Reviews and approval:** {role, version, date, result} · Approved by: {the approver, when, version, or: not yet}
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
| FID-012 | Returns | 07, 08 | Shipped in 2.4.0 | {date} | {the approver, by title} |
```

Dropped designs stay in the log with the reason: they answer the next person who has the same idea.
