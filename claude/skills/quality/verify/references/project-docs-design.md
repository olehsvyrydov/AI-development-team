# Audit of a functional design (`project-docs`)

By heading, not by number: a design may leave out a part that does not apply. The short form has the same names as bold
labels.

| # | Part | Passes when |
|---|---|---|
| 1 | Status line | Status, owner, date, version and part are filled |
| 2 | Why | A person with a problem, and a goal with a measure: today's value and a target, or an `Open:` line that names who will say |
| 3 | What stays out | At least one thing a reader would expect |
| 4 | What happens | Every flow has a before, steps and an after |
| 5 | What it refuses | At least: not allowed, not found, twice, and the other side silent, or a word on why one cannot happen. Each says what the person sees and what is stored |
| 6 | Rules and data | Each piece of data has one owner and a time it is kept; personal data is named or ruled out |
| 7 | How it is built | Every exchange says what happens when it fails or arrives twice; the option not taken is there with its reason |
| 8 | Security and personal data | Input, access, data or outside party that is new is named with its review, or it says that none is new |
| 9 | How we know it works | **Every flow and every refusal has a scenario.** Build the table flow or refusal → scenario and list what is missing |
| 10 | Going live | The way back and the stop condition are there |
| 11 | Open questions | Each has a role that answers and a date. A question that decides behaviour in "What happens" or "What it refuses" is still open: fail |
| 12 | Reviews and approval | The reviews that the triggers call for are there. "Approved" stands with the approver's title, a version and a date, and it is this version |

Short form: every part except Rules and data, and Security and personal data. It fails when the feature crosses parts, touches
money, personal data or access, takes new input, brings in a new outside party, or takes more than about a week: that calls for
the full form.

**Left-over placeholders:** any `{…}` from the template, `TBD`, `TODO`, `…` alone in a cell. An `Open:` line with the role that answers is an answer, not a
placeholder.

**Same names everywhere:** actors, states, data and refusal numbers are the same in the flows, the refusals, the exchanges, the
scenarios and the test plan. A number (a limit, a time) stands in one place or is equal in all.

**Verdict.** The lowest one that applies:

- All parts that apply pass: PASS, and `APPROVAL_GATE` may be set.
- A gap in the status line, What stays out, Security and personal data, Going live or Reviews and approval: PASS WITH NOTES when it
  can be closed without a decision, or when only the approver's yes is missing. FAIL, naming who decides, when any other decision
  is missing.
- A gap in Why, What happens, What it refuses, Rules and data, How it is built, How we know it works or Open questions: FAIL.

The gate stays unset until every gap is closed. The approval itself is the approver's; an audit never writes it into the page.
