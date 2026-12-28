# From context to code

How a system is taken apart and described from the outside in. For a new system, a new part, a drawing, a contract between two
parts, or a system that is rebuilt while it runs. Templates: [templates/system.md](templates/system.md) and
[templates/domain.md](templates/domain.md).

| Level | Whoever reads it can say | Where it stands | Drawn as |
|---|---|---|---|
| 1. Context | Who uses the system, what it meets outside, which goals it serves | System overview, upper half | One box for the system, the people and outside systems around it |
| 2. Containers | Which programs and stores run, which parts they hold, who owns which data, what passes | System overview, lower half | Every program and store, every arrow between them |
| 3. Components | What one part does and refuses, and how each rule is tested | Page of the part, its specification beneath it | The inside of one part, the container it runs in as the border |
| 4. Code | That the code does what level 3 says | Repository and its tests | Only what nobody understands from the code alone |

A container here is anything that is started or restarted by itself, a database or a file store included.

- **Down one level at a time.** The level above is approved first. With a roadmap its gates say so (`product-roadmap`). In the
  smallest projects (one person, one application, no roadmap): levels 1 and 2 are approved together.
- **Asked for several levels in one go.** With a roadmap: stop at the first gate and ask. Without one: write levels 1 to 3 as far as
  they were asked for, levels 1 and 2 as `Proposed`, level 3 as `In review`, and ask in order from the top. Code waits for the yes to level 3. A no to the upper level
  sends the lower one back as well.
- **Back up when an approved level turns out wrong.** Change that level first, have it approved again, then go down from there. A
  correction made only at the bottom leaves the pages above it false.
- **Start at the level that changes.** A feature inside one part starts at level 3, and most of them need a design and nothing
  else. A new outside system starts at level 1.
- **What a yes covers.** Level 1: the upper half of the overview with its goals. Level 2: the lower half, the domain page, the
  short pages of the parts, and with a roadmap its map. Decisions (ADR) are asked for one by one, in the same message.

## From the business to the parts

Parts are cut along the business, not along the technology: "Returns" can be explained to the person who works with it, "the
data layer" cannot.

1. **Listen to the work.** With the people who do it, or from what they wrote: what happens, in which order, in their words.
   Done when the main path can be told from start to end without a technical word.
2. **Name the areas**, and for each: is this what the business lives from (core), does it support that, or can it be bought? The
   core gets the most careful design.
3. **Find the contexts.** A context is the space in which each word has one meaning. "Order" is a basket with prices for sales and
   a parcel with a weight for the warehouse: two contexts. Write the words of each into the glossary. Done when no word on the
   main path has two meanings inside one context.
4. **Draw how they meet**: what passes, who has to follow when the other side changes, and where one meaning is translated into
   the other.
5. **Make each context a part**, with a number, a name and the data it alone owns. Several small ones may share a part. One context
   cut into two parts brings two owners of the same data. Done when every thing has one owner and every step of the main path a
   part.
6. **Decide what runs separately.** Start with one program that holds the parts as modules. A separate program needs a stated
   reason: it opens foreign files, it needs far more machines, it is released on other days, another team owns it, it is written
   in another language. The reason goes into a decision (ADR).

## Drawings

- **The source is text in the repository**, Mermaid, PlantUML or Structurizr DSL (there one file holds all levels), one folder for each level: `docs/diagrams/1-context/`,
  `2-containers/`, `3-components/`, `4-code/`, and `domain/` for contexts and things. The file is named after what it shows:
  `3-components/08-returns.mmd`. It changes in the same commit as what it shows. What is planned is drawn dashed or has "planned"
  in its name. The target of a rebuild has its drawings in `target/`, and they stay there with the record.
- **Drawings of one design** (its flow, its states, the levels as they will be) live in `designs/fid-014/` and stay there with the
  record. The drawings of the levels are others: a change on level 1 or 2 is drawn there as planned at once, the rest follows when
  the feature ships.
- **One source.** A wiki page shows the picture the build made from it, or an app of the wiki draws a copy, and links to the source. A page that is itself a file in the
  repository, where the viewer draws Mermaid, holds the drawing and no second file exists. No repository: the source stands under
  the picture.
- **The page says the same** in a table or in words.
- **Every arrow says what passes and how**: "order number and amount, JSON over HTTPS". An arrow that says "uses" hides the question.
- **Same names, same numbers** as in the tables: `C2`, `07 Orders`, `X3`.
- **One level on one drawing.** More than about twelve boxes: draw a part of it.

### Which drawing for what

| To show | Draw |
|---|---|
| Levels 1 to 3 | C4 drawing of that level |
| One path through several parts, in time | Sequence |
| The life of one thing | States |
| Things and how they belong together | Entities and relations |
| Where it runs | Deployment |

Syntax and examples: the diagrams reference of the solution architect skill.

## Four questions before a drawing is shown

| Question | Look for |
|---|---|
| Complete | Each person, outside system, program and store of the table is there, and each arrow has both its ends and a label |
| Narrow | What everything passes through; what stops when this one box stops; which outside party we cannot replace |
| Safe | Each arrow that crosses a border: is it encrypted, who may call, what personal data does it carry, and does it have to? |
| Growing | What happens at ten times the sizes on the page, and which box gives way first |

An answer that worries you goes to "Weak points we know", or becomes a question or a decision.

## Contracts between parts

A contract is a file in the repository, written before the two sides are built and changed in the same commit as the code. A project
that generates it from the code keeps the generated file there too, so that a review sees the change. The page links to it.

| Kind | Written as |
|---|---|
| Ask and wait for the answer, over HTTP | [OpenAPI](https://spec.openapis.org/oas/latest.html) |
| The same over gRPC or GraphQL | The `.proto` file, the schema |
| Tell, and go on: event, queue | [AsyncAPI](https://www.asyncapi.com/docs/reference/specification/latest) |
| Two parts inside one program | The public interface of the part in the code, with a test for each refusal |
| File or folder handed over | Name, format, how the reader knows that it is whole, what the reader leaves as a receipt |

It holds each call or event with its fields and their limits, every refusal with its code and what the caller should do, one real
example for each, what happens when the same message comes twice, and how old and new callers live side by side. Personal data is
marked on the field, in OpenAPI and AsyncAPI with an extension such as `x-personal-data: true`, and a field nobody needs is left out.

## Work that crosses several parts

One action that changes data in several parts can stop halfway. Describe it as a table: step, who does it, what happens when it fails
and who sees that it is stuck, what undoes it. The path that earns the money stands on the system overview, "The main path, end to
end"; every other one in its design, under "Exchanges", a row for each step with its "Fails" and "Undone by". "Undone by" is a step of its own with a test, for example "put the goods
back on sale". A step that cannot be undone goes last, or waits for a person.

## Rebuilding a system that runs

When a running system is rebuilt, today and target never share a page. The system overview says what runs today, with its faults. The
target is a page of its own, approved before the first step, with the way there: what moves, how long both sides run, how the data is
moved and compared, how to go back. Steps: "Rebuild a system that runs" in [scenarios.md](scenarios.md).

A change that comes with one feature or one part is no rebuild and needs no target page: an added row is "planned" on the overview;
a row that gains something names it with "(planned)" in its cell; the mark goes when it runs, and the words go with the mark when it
is dropped; a row in which something is replaced or taken away stands there twice under the same number, the new form "planned",
until the old one goes.
