# Template: domain and contexts

Written before the parts are cut, and kept true afterwards. How to get there: "From the business to the parts" in
[context-to-code.md](../context-to-code.md).

```markdown
# Domain and contexts

Status: Proposed · Owner: Business analyst and architect · Date: {date} · Version: 0.1

{What this business does, told as its main path from start to end, in the words of the people who do it.}

## Areas
| Area | What people do there | Core, supporting or bought | Why |
|---|---|---|---|
| Returns | Check goods that came back, pay the money back | Core | A quick refund brings customers back |

## Contexts
| Context | Question it answers | Owns | Words that mean something else next door | Becomes part |
|---|---|---|---|---|
| Returns | May this come back, and what does the customer get? | Return, inspection | "Order": here a number, a date and what was paid | 08 Returns |

## How the contexts meet
| From → to | What passes | Who follows whom | Who translates |
|---|---|---|---|
| Returns → Orders | Order number; back come date and amount paid | Returns follows Orders | Returns, where the answer comes in |

{Drawing of the contexts and their arrows}

## Things and how they belong together
| Thing | Known by | Belongs to, has | Important fields, with limits | Personal data |
|---|---|---|---|---|
| Return | Return number, never used twice | Belongs to one order, has 1 to 50 lines | Reason, one of a list; amount, at most what was paid | Indirect: the order number leads to the customer |

{Drawing of the things and their relations, when there is more than one}

## Open questions
| Question | Who answers | Since |
|---|---|---|
```

"Who follows whom": the side that needs the other one either follows it and changes when it changes, or shields itself with a
translation, or both agree on changes together. An outside party will not adapt to you: follow it, or shield yourself.

The page is approved together with level 2 and is `Current` from the day the first part runs.

The words themselves live in the glossary; this page names only those with two meanings. Fields in full detail belong to the
specification of the part.
