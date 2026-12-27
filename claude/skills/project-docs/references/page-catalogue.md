# Page catalogue

Find the row, open the template, fill it. The template is the list of what the page must contain, together with the status line
of the skill, which every page gets even where the template leaves it out. `# Title` in a template is the title of the page; in a
wiki it does not stand in the body a second time. "Kind": L is a living page,
R is a record. "From" says when a project starts to need the page: **S** from the first week, **M** when a second person or a
second part joins, **L** when several teams, clients or a regulator depend on it, or the event in words.

## Home and 1. Product

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| Home | What is this, what is happening now, where is everything? | L | Product owner | S | "Now and next" changes; a section appears | [templates/product.md](templates/product.md) |
| Product overview | For whom, which problem, what is it not? | L | Product owner | S | The audience, the problem or the scope changes | same |
| Goals and measures | What result do we want and how do we see it? | L | Product owner | S | A goal is reached, dropped or measured | same |
| People and roles | Who decides what, whom do I ask? | L | Product owner | M | A role changes hands | same |
| Requirements | What must the product do, in the users' terms? | L | Business analyst | M | A requirement is added, changed or dropped | same |
| Go-to-market | How do people hear about it and start using it? | L | Marketing | L | A launch is planned or measured | Marketing skill: `apex/references/templates.md` |

## 2. Roadmap

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| Map | What is now, what is next, in what state is each part? | L | Product owner | M | A session that worked on a part ends | [product-roadmap map](../../product-roadmap/references/map-template.md) |
| Risks | What could go wrong and what do we do about it? | L | Product owner | M | A risk appears, changes or happens | [templates/team.md](templates/team.md) |
| Open questions | What do we not know, who answers, since when? | L | Whoever asks | S | A question is asked or answered | same |

A project with one part keeps "Now and next" on Home and needs no map.

## 3. System and 4. Modules

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| System overview | Who uses it, what runs, what does it talk to, who owns which data (levels 1 and 2)? | L | Architect | S | A person, a goal, a container, an outside system, an exchange or a data owner changes; a planned row starts to run | [templates/system.md](templates/system.md) |
| Domain and contexts | Which areas does the business have, where does a word change its meaning, which things exist and how do they belong together? | L | Business analyst and architect | Level 2 of a system with more than one part, or one word with two meanings | A context or a thing appears, is split or changes its owner | [templates/domain.md](templates/domain.md) |
| Target of a rebuilt system | Where do we want to go from what runs today, and by which steps? | R once reached | Architect | A running system is replaced or taken apart | A step is done; the target changes, then its approval is asked again | [templates/system.md](templates/system.md) |
| Quality targets | How fast, how available, how safe must it be? | L | Architect | M | A target is set, measured or missed | [templates/system.md](templates/system.md) |
| Security and data protection | What do we protect, from whom, how; which personal data do we hold? | L | Security | First login, personal data or outside input | Data, access or an outside party changes | [threat model](../../operations/secops/secops-engineer/references/report-templates.md), data table in [templates/system.md](templates/system.md) |
| Module | What does this part do now, what does it own, what does it refuse? | L | Developer of the part | M, or level 2 of a roadmap | A feature that touches it ships; before that, a level is approved | [templates/system.md](templates/system.md) |
| Part specification | Every use case of this part, with refusals and test scenarios (level 3 of the roadmap, `SPEC_APPROVED`) | R once built | Architect | The product has a roadmap with gates | A new version is needed: its gate goes back, see `product-roadmap` | "Specification of a part" in [templates/design.md](templates/design.md): Sections 3 to 9, 11 and 12 of the full design and its steps, as "07 Orders: specification" beneath the module page, or a link to the repository |
| Interface or API | How do I call it, and what does it refuse? | L | Developer | A second part or an outside caller uses it | The contract changes, in the same commit | A file in the repository, see "Contracts between parts" in [context-to-code.md](context-to-code.md); the page links to it |

## 5. Designs and 6. Decisions

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| Functional design (FID) | How will this feature behave, refusals included, and how is it built and tested? | R after shipping | Business analyst and architect | A feature that takes more than a few days, crosses parts, or brings in new data, and every feature that calls for the full form | Review; a change during the build; shipping | [templates/design.md](templates/design.md) |
| Test plan | How do we show that it works and refuses? | R | Tester | With the design | The design changes | [test plan](../../quality/testing/tester/references/templates.md) |
| Design log | Which designs exist and in what state? | L | Architect | First design | Any design changes status | [templates/design.md](templates/design.md) |
| Decision (ADR) | What did we choose, against what, why, and what does it cost us? | R | Whoever writes it; the approver decides | S | Never: a new one replaces it | [ADR](../../../templates/adr-template.md) |
| Decision log | Which decisions hold today? | L | Architect | First decision | Any decision changes status | [templates/decisions.md](templates/decisions.md) |

## 7. Releases

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| Release | What is in this version, is it ready, how do we go back? | R once released | Product owner | First version others use | A check passes or fails; the decision is made | [templates/releases.md](templates/releases.md) |
| Pre-release (alpha, beta, release candidate) | Who tries what, what is known to be broken, when is this stage over? | R once it ends | Product owner | First version given to testers | Feedback arrives; the stage ends | same |
| Release notes | What changes for me as a user? | R | Technical writer | First version others use | Written once per version | same |
| Known issues | What is broken now, and how do I get around it? | L | Tester | First pre-release | An issue is found or fixed | same |
| Changelog | What changed for a developer? | L | Developer | S | Every change | In the repository: [Keep a Changelog format](../../specialized/technical-writer/references/commit-and-docs.md) |

## 8. Operations

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| Environments | What runs where, how do I reach it, where are its secrets kept? | L | DevOps | First deployment | An environment changes | [templates/operations.md](templates/operations.md) |
| Runbook | This alert fired or this task is due: what do I do? | L | SRE | First thing that can wake someone | It was used and something was missing | same |
| Incident | What happened, what did it do to people, what do we change? | R once closed | Whoever led the response | First incident | Until its actions are closed | same |
| On-call | Who is called, how, and who comes next? | L | SRE | Someone is on call | The rota changes | same |

## 9. Team and knowledge

| Page | Question it answers | Kind | Owner | From | Update when | Template |
|---|---|---|---|---|---|---|
| How we work | How does work go from idea to done here? | L | Scrum master | M | A working rule changes | [templates/team.md](templates/team.md) |
| Onboarding | What do I do in my first day and week? | L | Last person who joined | M | A newcomer got stuck | same |
| Glossary | What does this word mean in this project? | L | Business analyst | S | A word is used in two senses, or a new one appears | same |
| How-to | How do I do this one task? | L | Whoever does it | Asked twice | The steps change | same |
| Troubleshooting | I see this symptom: what is it? | L | Whoever solved it | Solved twice | A new cause is found | same |
| Research | What did we want to know, what did we find? | R | Whoever ran it | First investigation | Never: a new one follows | [bug investigation](../../../templates/investigation-report-template.md), research in [templates/team.md](templates/team.md) |
| Sources | Which documents and data did we receive, from whom, when? | L | Business analyst | A client or outside party sends something | Something arrives | [templates/team.md](templates/team.md) |
| Meeting | What was decided and who does what? | R | Whoever called it | A meeting with decisions | Never | same |
| Sprint, retrospective | What did we plan, what did we learn? | R | Scrum master | The team works in sprints | During the sprint | [sprint](../../../templates/sprint-template.md), [retrospective](../../../templates/retrospective-template.md) |

## When a client reads the space

These belong in the internal space of the docs card: risks, open questions among yourselves, agreements in People and roles, weak
points, "Where a stranger is stopped", security, environments, runbooks, incidents, on-call, test results, and section 9 except the glossary, how-tos meant for
the client, and the notes of joint meetings. Links to tickets and code only where the client can open them.

## Older names

| You meet | It is here |
|---|---|
| Product Vision & Strategy | 1. Product |
| Feature Vision, feature brief | The first half of the functional design, sections 1 to 6 |
| Dev feature document, technical design | The second half, sections 7 to 10 |
| Approval Checklist | The review and approval tables of the design; for a version, the readiness table of the release |
| Investigation | Research, under 9. Team and knowledge |
| Test Plans section | The test plan, beneath its design |
| Knowledge Base | 9. Team and knowledge |

## Right-sizing

- **One person, one application**: Home, Product overview with goals on the same page, System overview, Decision log, Glossary.
  Five pages; open questions stand on Home until there are more than five of them. Everything else waits for its "From" event, and
  such an event counts in every size: the first personal data brings the data protection page.
- **A small team, several parts**: add the map, domain and contexts, a page per part, designs, releases, one runbook, How we work.
- **Clients, several teams or a regulator**: add data protection, quality targets, test plans, incidents and the approvals
  with titles and dates on designs, decisions and releases.

An empty page is worse than a missing one: it tells the reader that someone took care of the subject. Create a page when there
is something true to put on it.

A document that is not in this list: [template-sources.md](template-sources.md).
