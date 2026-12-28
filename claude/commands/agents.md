---
description: List all available AI Development Team agents and their specializations
---

# AI Development Team — Agent Directory

> **Two-tier roster.** A **core team** (15) you'll use on most work, plus **optional specialists** loaded when a task needs them. **Technology stacks are not separate agents** — a role agent (e.g. `/be`) detects the project's stack and loads the matching `references/<stack>.md`. So "build a FastAPI endpoint" still routes to `/be`. The exception: **core languages** (Rust, Java, TypeScript; SQL with dialect branches) are knowledge skills under `skills/development/languages/` that auto-load from context — no persona, no command.
>
> **Naming:** role commands (`/arch`, `/be`, `/fe`) are standard; persona aliases (`/jorge`, `/james`, `/finn`) invoke the same agent.

## Core team (15)

| Role Command | Alias | Name | Role | Stacks / specializations (as references) |
|---|---|---|---|---|
| `/po` | `/max` | Max | Product Owner — vision, backlog, Epics | — |
| `/ba` | `/anna` | Anna | Business Analyst — research, requirements | — |
| `/sm` | `/luda` | Luda | Scrum Master — board integrity, retrospection | — |
| `/arch` | `/jorge` | Jorge | Solution Architect (hard gate, when triggered) | GraphQL |
| `/secops` | `/soren` | Soren | Security Engineer (hard gate, when triggered) | — |
| `/fe` | `/finn` | Finn | Frontend Developer | React/Next (default), Angular, Vue, Flutter, JavaFX desktop |
| `/be` | `/james` | James | Backend Developer | Java/Spring (default), Kotlin, Python/FastAPI, PHP/Laravel, Quarkus, Kafka, HMRC MTD, Rust (via the `rust` language skill) |
| `/rev` | — | Rev | Code Reviewer | backend (Java/Kotlin), frontend (TS/React), PHP, Rust & SQL (via the language skills) |
| `/qa` | `/rob` | Rob | Test Designer — test cases, BDD specs | — |
| `/e2e` | `/adam` | Adam | E2E Automation — Playwright | Cucumber/BDD |
| `/ui` | `/aura` | Aura | UI/UX Designer — design systems | JavaFX desktop design |
| `/devops` | — | — | DevOps Engineer — IaC, CI/CD, K8s | Terraform/OpenTofu |
| `/legal` | `/alex` | Alex | Legal Counsel — contracts, GDPR, risk | UK / English & Welsh law (persona Alex) |
| `/fin` | `/inga` | Inga | Accountant & CFO — tax, VAT, forecasting | UK tax (persona Inga), UK self-employment |
| `/mkt` | `/apex` | Apex | Marketing — GTM, positioning | — |


## Cross-cutting skills (no persona — load by name when the situation matches)

These are process skills rather than roles. They are picked up automatically from their descriptions, but can be invoked directly.

| Skill | Load it when |
|---|---|
| `workflow-engine` | Any development task, and before every handoff — decides which gates apply |
| `fid-lifecycle` | Moving work between Backlog → investigation → design doc/epic → tickets → Done; creating an epic; adding a ticket to an existing epic |
| `product-roadmap` | A product made of several parts: creating or changing its roadmap, going down a level from context to code, "where are we and what is next", ending a session that worked on a part |
| `project-docs` | Creating, updating or tidying pages of the project's wiki or `docs/` folder: product, system, modules, functional designs, decisions, releases and pre-releases, runbooks, glossary; setting up the documents of a new project; "where does this belong" |
| `verify-landed` | After any behaviour-changing edit, and before claiming a finding fixed or a criterion met |
| `review-tier` | Before spending a multi-agent code review — decides how much review to buy and scopes it |
| `model-selection` | Before launching subagents or a workflow; whenever about to spend a strong model on volume |
| `research-method` | A question needs measuring rather than deciding; designing an experiment; writing up a result |

## Optional specialists (load on demand)

| Command | Agent | Domain |
|---|---|---|
| `/ai` | ai-engineer | LLM product features: RAG, agents, prompts, evals, guardrails |
| `/data` | data-engineer | Analytics pipelines: ETL/ELT, dbt, warehouse, streaming |
| `/dba` | dba | OLTP databases: schema, indexing, query tuning, migrations (dialect depth via the `sql` language skill) |
| `/sre` | sre-engineer | Reliability: SLOs, observability, incidents (owns `RELIABILITY_OK`) |
| — | mlops-engineer | ML/inference infra: model serving, pipelines, cost |
| `/ux` | ux-researcher | User research: interviews, usability, IA, personas |
| `/perf` | performance-engineer | Web Vitals, profiling, budgets, load testing (owns `PERF_OK`) |
| `/ios` `/android` | native-mobile-developer | Native iOS (Swift/SwiftUI) & Android (Kotlin/Compose) |
| `/ext` | browser-extension-developer | Browser extensions: MV3 manifest & permissions, service worker, injection, tabs/groups |
| `/verify` | verify | QA Auditor — completeness + workflow gates (`APPROVAL_GATE`, `VERIFIED`) |
| `/kai` | kai | Self-improving meta-agent (human-approved rules → proposed skill updates) |
| — | technical-writer | C4 diagrams, ADRs, API docs, READMEs |
| — | backend-tester | Backend unit/integration TDD (JUnit, Testcontainers) |
| — | frontend-tester | Frontend unit/integration (Vitest, RTL) |

## Stacks & specializations live as references or language skills (not command agents)

Folded into their parent role's `references/` — the role agent self-routes to them:

| Parent | References |
|---|---|
| `/fe` | `angular.md`, `vue.md`, `flutter.md`, `javafx-desktop/` |
| `/be` | `kotlin.md`, `fastapi.md`, `laravel.md`, `quarkus.md`, `spring-kafka.md`, `hmrc-api/` |
| `/rev` | `backend-review.md`, `frontend-review.md`, `php-review.md` |
| `/e2e` | `cucumber-bdd.md` |
| `/arch` | `graphql.md` |
| `/devops` | `terraform.md` |
| `/ui` | `javafx-design/` |
| `/legal` | `uk/` |
| `/fin` | `uk/`, `uk-self-employment.md` |

**Language skills (auto-load from context):** `skills/development/languages/` — `rust/`, `java/`, `typescript/`, and `sql/` (Postgres, MySQL, Oracle, SQLite branches). No persona, no command; their descriptions trigger whenever that language is written or reviewed, and `/be`, `/fe`, `/dba`, `/rev`, `/arch` route into them.

## Additional Commands

| Command | Description |
|---|---|
| `/bug` or `/issue` | Report a bug — triggers investigation workflow |
| `/kai` | Propose `SKILL.md` updates from human-approved working-rules — emits a diff, never applies |
| `/design-sprint` | Orchestrate UI design → frontend implementation |
| `/address-review` | Answer the review on a pull request in one pass — fix, push, reply to and resolve each open thread; a question for the owner waits |
| `/reviewer` | Alias for `/rev` · `/tester` alias for `/qa` |
| `/agents` | This directory |

## Workflow

```
/po+/ba -> /arch -> /secops -> [/fin] -> [/legal] -> [/ui] -> /fe|/be -> /rev -> /qa + /e2e -> /verify
```
All gating is proportional and applied by the `workflow-engine` skill. See `claude/skills/disambiguation.md` to pick the right agent when domains overlap.

## Skill Locations

- **User-level** (global): `~/.claude/skills/`
- **Project-level**: `.claude/skills/` (overrides user skills with the same name)
