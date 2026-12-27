# Audit of a functional design (`project-docs`)

By heading, not by number: a design may leave out a part that does not apply. The short form has the same names as bold
labels.

| # | Part | Passes when |
|---|---|---|
| 1 | Status line | Status, owner, date, version and part are filled |
| 2 | Why | A person with a problem, and a goal with a measure: today's value and a target, or an `Open:` line that names who will say |
| 3 | What stays out | At least one thing a reader would expect |
| 4 | Who | Every actor of the flows is there with what they may and may not do. Words with a special sense are explained |
| 5 | What happens | Every flow has a before, steps and an after. A flow in which somebody can choose or something can fail is drawn |
| 6 | What it refuses | At least: not allowed, not found, twice, and the other side silent, or a word on why one cannot happen. Each says what the person sees and what is stored |
| 7 | Rules and data | Every new or changed field has a type, limits, one owner and a time it is kept, whatever the data is about; personal data is named or ruled out; or it says "no new data". Drawn when there is more than one thing or more than two states |
| 8 | How it is built | Each level says what changes on it, or that nothing does; a level from 1 to 3 that changes and has more than two boxes is drawn; a change on level 1 or 2 is approved on the system overview. Every exchange says what happens when it fails or arrives twice and, when data in several parts changes, what undoes it; the option not taken is there with its reason |
| 9 | Security and personal data | A new source of input, access, personal data or outside party is named with its review, or it says that none is new |
| 10 | How we know it works | **Every flow and every refusal has a scenario.** Build the table flow or refusal → scenario and list what is missing |
| 11 | Going live | The way back and the stop condition are there |
| 12 | Open questions | Each has a role that answers and a date. A question that decides behaviour in "What happens" or "What it refuses" is still open: fail |
| 13 | Reviews and approval | The reviews that the triggers call for are there. "Approved" stands with the approver's title, a version and a date, and it is this version |

Short form: every part except Security and personal data. It fails when the feature crosses parts, touches
money, personal data or access, takes input from a new source (upload, import, another system), brings in a new outside party, or
takes more than about a week: that calls for the full form.

Specification of a part: Why, What stays out and Going live do not apply. Each of its steps says what is built and what proves it.
Its gate is `SPEC_APPROVED`, set after the approver's yes.

**Left-over placeholders:** any `{…}` from the template, `TBD`, `TODO`, `…` alone in a cell. An `Open:` line with the role that answers is an answer, not a
placeholder.

**Same names everywhere:** actors, states, data and refusal numbers are the same in the flows, the refusals, the exchanges, the
scenarios and the test plan. A number (a limit, a time) stands in one place or is equal in all.

**The whole of it.** From this page and what it links to, can you say how the feature works, from who uses it down to each field it
stores? What you had to guess is a gap in the part where it belongs.

**Verdict.** The lowest one that applies:

- All parts that apply pass: PASS, and `APPROVAL_GATE` may be set.
- A gap in the status line, What stays out, Security and personal data, Going live or Reviews and approval: PASS WITH NOTES when it
  can be closed without a decision, or when only the approver's yes is missing. FAIL, naming who decides, when any other decision
  is missing.
- A gap in Why, Who, What happens, What it refuses, Rules and data, How it is built, How we know it works or Open questions: FAIL.

The gate stays unset until every gap is closed. The approval itself is the approver's; an audit never writes it into the page.
