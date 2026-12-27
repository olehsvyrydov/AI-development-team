# Building the space

## Home

Home has three jobs: say what the project is, say what is happening now, and lead to everything else. It fits on two screens.
Template: [templates/product.md](templates/product.md).

The tool's default home page (welcome text, activity stream, empty widgets) is replaced on the first day. A reader who meets it
concludes that nobody lives here.

## Names

| Thing | Form | Example |
|---|---|---|
| Section | Number, full stop, name | `4. Modules` |
| Part | Two-digit roadmap number, name | `07 Orders` |
| Goal | `G` and a number, from the product overview | `G2` |
| Container, exchange | `C` or `X` and a number, inside the system overview | `C2 Main application`, `X3` |
| Design | `FID-` and three digits, name | `FID-012 Returns` |
| Decision | `ADR-` and three digits, what was decided | `ADR-007 One database per module` |
| Release | The exact version | `2.0.0-beta.1` |
| Incident | Date, what people noticed | `2026-03-14 Orders could not be paid` |
| Meeting | Date, subject | `2026-03-14 Client review of returns` |
| Any other page | What the reader would type into the search | `Restore a backup` |

- A decision's title states the choice, so that the log can be read without opening the pages: "One database per module" tells
  the reader something, "Database" does not.
- The next free number comes from the log, read immediately before you take it. Two sessions that both took ADR-008: the page
  created first keeps the number, the other one takes the next free number, and its links are corrected.
- An existing series goes on in its own form. A space that has `ADR-12` gets `ADR-13`, not `ADR-013`.
- Many wikis allow a title only once in a space. Titles such as "Overview" collide; "Orders: overview" does not.
- Titles are plain text. `&`, `<` and quotation marks are typed as they are.

## Words the space already uses

A space that says "Agreed" for Accepted and "Replaced" for Superseded, or says it in another language, keeps its words. The docs card
lists them: `Statuses: Accepted = "Agreed", Superseded = "Replaced"`. The rule about who may set them stays the same. Where "Agreed"
is the word for Accepted, the note about an earlier agreement under a proposed decision reads `Settled on {date}: {source}`, so that
nobody takes it for the approval.

## A page or a folder

Give a section a page when it needs an index, a rule or an introduction, which is nearly always the case for 5, 6 and 7: the
log is the section's page. A bare folder is enough when its children speak for themselves. Three levels below Home are plenty;
a fourth usually means that a part deserves its own section page.

The index of a section shows number, title, status and date, newest first for records, in number order for parts. When the wiki
can build it from the pages themselves, let it: a list kept by hand is out of date after the first forgotten line.

## Wiki pages for a docs folder

Same tree, as folders: `docs/README.md` is Home, `docs/6-decisions/README.md` is the log, `docs/4-modules/07-orders.md` is a
part. The main page of a section is the `README.md` of its folder: the product overview in 1, the map in 2, the system overview in 3,
the logs in 5 and 6. The status line and the kinds are the same. Moving to a wiki later: scenario "Move the documents to a wiki" in
[scenarios.md](scenarios.md).

## Several languages

- One language is written first and is the one that counts when they differ. The docs card names it.
- Each page links to its counterpart in the line under the status. Both carry the same numbers, statuses and dates.
- Each further language is a tree of its own with the same section numbers, under a page named after the language ("Deutsch").
  Where a title may exist only once in a space, a title that would be the same gets the language: `07 Orders (DE)`.
- An update is done when every language has it. When a translation cannot be finished now, its status line says
  `Outdated: {first language} changed on {date}`.
- Names of parts, ids, commands and quotations stay as they are.

## A space the client reads

- "Read by: client" on the docs card changes what may be written: see "What never goes on a page" in the skill.
- Internal pages live in another space, named on the docs card; which ones, says the [page catalogue](page-catalogue.md). A restricted page inside a client space is one wrong click away from being read, and its
  title may already say too much.
- "Proposed" stands next to everything the client has not agreed to, and "Agreed with {role}, {date}" next to what they have.
- Write the sentence the client would use. Names of tools, branches and tickets belong on internal pages.
- Before the first page goes in, ask the user who has access.

## Several products

One space per product. What they share (how we work, brand, infrastructure) lives in one place, and the products link to it.
A product that is a part of a larger one has a page under `4. Modules` there with a link to its own space. The same section
numbers in every space let a person who knows one find their way in all.

## People

People appear by role or title, the approver included, and never by name. A mention shows a name as well, so it stays off the
page. Names, telephone numbers and addresses live in the tool that needs them, the on-call tool for example, and the page links
to it.
