# Where to get a template that is not here

Order of search: the project's own templates, this skill's `templates/`, the framework's `templates/` and role skills, the wiki's
template gallery (see its adapter), then the sources below. Links checked on 27 December 2026, and
the licences that are named; "see site" means: look there before you copy.

| You need | Source | What it gives | Licence |
|---|---|---|---|
| A decision record | [MADR 4.0](https://adr.github.io/madr/) | The shape of our ADR template, with all optional fields | MIT or CC0 |
| | [Collection of ADR templates](https://adr.github.io/adr-templates/) | Nygard's short form, Y-statement and others | See site |
| A description of the architecture | [arc42](https://arc42.org/overview) | Twelve sections, from goals to risks and glossary | CC BY-SA 4.0 |
| | [C4 model](https://c4model.com/) | Four levels of diagrams, and what belongs on each | CC BY 4.0 |
| | [C4-PlantUML](https://github.com/plantuml-stdlib/C4-PlantUML), [C4 in Mermaid](https://mermaid.js.org/syntax/c4.html) | Levels 1 to 3 as text | MIT |
| Contexts and how they meet | [Bounded context canvas](https://github.com/ddd-crew/bounded-context-canvas), [Context mapping](https://github.com/ddd-crew/context-mapping), [Starter process](https://github.com/ddd-crew/ddd-starter-modelling-process) | One sheet for a context, the kinds of relation, the steps from business to code | CC BY-SA 4.0 |
| A contract between two programs | [OpenAPI](https://spec.openapis.org/oas/latest.html), [AsyncAPI](https://www.asyncapi.com/docs/reference/specification/latest) | Calls that wait for an answer; events and queues | Apache 2.0 |
| A design document | [Design docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/) | When to write one, trade-offs, alternatives | Article: link, do not copy |
| A proposal many people must agree on | [Rust RFC template](https://github.com/rust-lang/rfcs/blob/main/0000-template.md) | Motivation, explanation for users, drawbacks, open questions | See site |
| | [Kubernetes enhancement proposal](https://github.com/kubernetes/enhancements/tree/master/keps/NNNN-kep-template) | Graduation from alpha to stable, readiness for production, way back | Apache 2.0 |
| A changelog | [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) | Headings and rules | MIT |
| Version numbers | [Semantic Versioning](https://semver.org/) | What each number means, how pre-releases are ordered | CC BY 3.0 |
| An incident review | [Google SRE: example postmortem](https://sre.google/sre-book/example-postmortem/) | A filled example | CC BY-NC-ND: learn from it, do not copy |
| A launch checklist | [Google SRE: launch checklist](https://sre.google/sre-book/launch-checklist/) | Questions before a public launch | as above |
| Service level targets | [Google SRE workbook: SLO document](https://sre.google/workbook/slo-document/) | A filled example | as above |
| User documentation | [Diátaxis](https://diataxis.fr/) | Tutorial, how-to, reference, explanation, and why not to mix them | See site |
| Threat model | [OWASP threat modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) | Four questions and the steps | CC BY-SA 4.0 |
| Record of personal data (UK, EU) | [ICO documentation guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/documentation/) | What the record must hold, with spreadsheets | See site |
| Goals and key results | [Google re:Work](https://rework.withgoogle.com/) | How to write and grade them | See site |

## Bringing one in

1. Take the headings that answer a question somebody has. Drop the rest; an unanswered heading is noise on every page made from
   it.
2. Add the status line of this skill, and the parts most templates lack: refusals and failures, what is out of scope, open
   questions with the role that answers.
3. Write it in your own words where the licence forbids changed copies (ND), keep the attribution where it asks for it (BY),
   and pass on the same licence where it demands that (SA).
4. Used a second time with success: propose it as a project template, and link it from "How we work".
