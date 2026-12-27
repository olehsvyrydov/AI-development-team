# Asking for Knowledge — the plugin's own skills, sources, and other agents

A review is as good as what its reviewer knows about the thing reviewed. When a dimension rests on knowledge
the reviewer lacks or is unsure of, **look it up or ask** before judging. A guess that reads like a finding
costs the author more than a question does.

## When

| The review meets | For example |
|---|---|
| A rule of a domain | how a tax is rounded, what a consent must record, how long data may be kept |
| A mechanism | a token format, a cipher mode, a retry or consensus protocol |
| A platform | how a database takes its locks, when a framework renders, what a runtime guarantees |
| The history of a decision | why the design rejected the simpler way |
| A claim that deserves a second reading | a blocking finding that nobody but the reviewer has checked |

## Where to look, in this order

1. **The project's own documents**: its specification, decision records, glossary and the comments in its
   code.
2. **The plugin's knowledge.** Load the reference of the skill that owns the domain.
   `../../../../disambiguation.md` names the owner of a task; the knowledge is in these folders of the skills
   folder, four levels above this file (`../../../../`):

   | Domain | Folder |
   |---|---|
   | Security, sign-in, cryptography, threat modelling, supply chain | `operations/secops/secops-engineer/references/` |
   | Architecture, patterns, events, storage choices | `architecture/solution-architect/references/` |
   | Schemas, indexes, migrations, locking | `development/data/dba/dba/` and `development/languages/sql/` |
   | A language: Java, Rust, TypeScript, SQL | `development/languages/` |
   | A frontend framework | `development/frontend/react/frontend-developer/references/` |
   | Native iOS and Android | `development/mobile/native/native-mobile-developer/` |
   | Speed and load | `quality/performance/performance-engineer/` |
   | Reliability, monitoring, incidents | `operations/sre/sre-engineer/` |
   | Infrastructure, pipelines | `operations/devops/devops-engineer/` |
   | Data pipelines and warehouses | `development/data/data-engineer/` |
   | Features built on a language model | `development/ai/ai-engineer/` |
   | Accessibility and usability | `design/ux-research/ux-researcher/` and `design/ui-designer/` |
   | Tax and accounting | `compliance/accountant/` |
   | Law, contracts, privacy | `compliance/legal-counsel/` |

3. **A primary source**: the standard, or the manual of the version in the lock file, read with the
   documentation lookup of the reviewer skill.
4. **Another agent**, asked one bounded question.

## A file, or an agent

Load the file when it answers the question. Ask an agent in three cases:

- **Judgement** that the reference does not give: how its rule applies to this code.
- **A second reading** of a blocking claim, by a reader who is not anchored on the reviewer's own.
- **Volume**: reading that would crowd the review out of its context, such as a large module outside the
  change or a long standard.

## How to ask an agent

- **One question for each agent**, answerable in a paragraph.
- **The brief holds**: the question; the evidence, as `file:line`, the excerpt and how to reproduce it; what
  is already ruled out; the knowledge to load, by its folder above; and the form of the answer.
- **The form of the answer**: a claim, the source or the line that supports it, and how sure it is. "I do not
  know" is an answer.
- **The brief leaves out the reviewer's conclusion.** An agent handed a hypothesis tends to return it
  confirmed. For a second reading, ask for the claim to be refuted.
- **The agent only reads**: it changes nothing and posts nothing.
- **Model and effort** follow the `model-selection` skill: the most capable model for a second reading of a
  blocking claim, a cheaper one for a lookup.

## What comes back

An answer is a **candidate**. It becomes a finding once it is reproduced, traced line by line, or backed by
the source it names, which the reviewer opens. An answer without a source stays "from reading only". Where
two answers disagree, evidence settles it, or it goes to the owner as a question. The reviewer stays
answerable for the verdict.

## What no agent knows

What should be built, which risk to accept and which of two behaviours is wanted are the owner's:
`❓ QUESTION (owner)`. An agent can say what a law or a standard requires. Whether the project accepts falling
short of it is for the owner.

## Cost and record

- Loading a reference needs no asking.
- One question to an agent goes ahead, a second reading of one blocking claim included: it is named in the
  review plan when the quick pass can see the need, and in the reply when the need shows later. An independent
  check of every blocking claim, and several agents reading for breadth, belong to the most effective grade
  and wait until the requester takes it.
- The reply says what was consulted: the references, the questions put to agents, and what each settled.
- Nothing that is posted names a role, a persona or an agent. A finding stands on its evidence and its
  source.
