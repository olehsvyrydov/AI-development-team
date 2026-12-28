---
description: "Verification & Completion Auditor — adversarial completeness audit + workflow gate check. Run with /verify proposal | devdoc | code | all."
---

# /verify — Verification & Completion Auditor

@${CLAUDE_PLUGIN_ROOT}/skills/quality/verify/SKILL.md

Work by the skill above. If its text is not there, read `.claude/skills/quality/verify/SKILL.md` in the project or, when the project has none, in the home folder. If you cannot read that either, say so and stop. It is adversarial by design — it assumes work is incomplete until proven otherwise, catching placeholder content, traceability gaps, missing tests, security holes, and specification drift.

It also **owns two workflow gates** (consult the `workflow-engine`):
- **`APPROVAL_GATE`** — pre-implementation readiness (AC present, upstream gates passed, no placeholders).
- **`VERIFIED`** — final completeness audit before a ticket is Done.

## Usage
```
/verify proposal   # audit a feature proposal
/verify devdoc     # audit a dev/feature document
/verify code       # audit implementation vs spec
/verify all        # all applicable checkpoints
```
In the file-based default, audit the markdown tickets/docs; Confluence/Jira are optional overlays.
