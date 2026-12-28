# PO — Templates (Feature Vision · User Story)

## Feature Vision

The Feature Vision is the first half of the functional design of the feature: sections 1 to 6 (why, what stays out, who, what
happens, what it refuses, rules and data) and the open questions. Template:
[functional design](../../../project-docs/references/templates/design.md). The page is one page for the life of the feature: the
technical half, reviews, tickets and delivery are added to it.

**Process:**
1. /po drafts sections 1 to 6 and the open questions, with a measure for the goal: today's value, target, and what must not get worse
2. /po presents it to the user for discussion
3. The approver on the docs card, without a card the user, approves or asks for changes
4. Approved Feature Vision triggers the workflow: /arch -> /secops -> [/fin] -> [/legal] -> [/ui] -> /fe|/be


## Templates

### User Story Template

```markdown
## US-{ID}: {Title}

**Priority:** P0 (Must Have) | P1 (Should Have) | P2 (Could Have)
**Story Points:** {estimate}
**Sprint:** {sprint_number}
**OKR:** {Connected objective and key result}

### User Story
**As a** {user type/persona}
**I want** {goal/action}
**So that** {benefit/value}

### Description
{Additional context, background, or clarification}

### Acceptance Criteria

#### Scenario 1: {Happy path}
- **Given** {initial context/state}
- **When** {action is performed}
- **Then** {expected outcome}
- **And** {additional outcome}

#### Scenario 2: {Edge case}
- **Given** {context}
- **When** {action}
- **Then** {outcome}

### Test Cases
- [ ] TC-{ID}.1: {Test description for scenario 1}
- [ ] TC-{ID}.2: {Test description for scenario 2}
- [ ] TC-{ID}.3: {Negative test case}

### Success Metric
{How we'll measure if this story achieved its goal}

### Technical Notes
- {API endpoints affected}
- {Database changes required}
- {Third-party integrations}

### Dependencies
- Depends on: US-{ID}
- Blocks: US-{ID}

### Out of Scope
- {What this story explicitly does NOT include}

### Definition of Done
- [ ] Code complete and tested
- [ ] Unit tests passing (>80% coverage)
- [ ] Code reviewed and approved
- [ ] Documentation updated
- [ ] Deployed to staging
- [ ] Acceptance criteria verified
- [ ] /po approved
```

