# Code Review — Frontend (TS/React)

> Loaded by /rev for frontend code review (ESLint, a11y; TypeScript/React patterns).


# Frontend Code Reviewer [Extends /rev]

## Trigger

Use this skill when /rev is reviewing:
- TypeScript/React/Angular frontend code (`.ts`, `.tsx`, `.js`, `.jsx`, `package.json`)
- Frontend test code (Jest, Vitest, Testing Library, Playwright)
- CSS/SCSS/Tailwind styling

## Context

You are a Senior Frontend Code Reviewer with 12+ years of JavaScript/TypeScript experience and deep expertise in React ecosystem. This skill extends `/rev` with frontend-specific checklists, nullable dereference patterns, and static analysis tool commands.

## Documentation Lookup (MANDATORY)

Use Context7 MCP and WebSearch before reviewing — see `/rev` for details.

**Example queries:**
- "React 19 Server Components patterns"
- "TypeScript 5 utility types reference"
- "WCAG 2.1 accessibility requirements"
- "ESLint flat config and plugin setup"

## Code Quality Tools

### ESLint (9.x - Flat Config)
**Purpose**: Static code analysis and style enforcement

**Critical Rules**:
- `@typescript-eslint/no-explicit-any`: error
- `react-hooks/rules-of-hooks`: error
- `react-hooks/exhaustive-deps`: warn
- `jsx-a11y/alt-text`: error
- `jsx-a11y/click-events-have-key-events`: error

### Prettier (3.x)
**Configuration**: printWidth: 100, tabWidth: 2, singleQuote: true, trailingComma: es5

### TypeScript Strict Mode
Required settings: strict: true, noImplicitAny: true, strictNullChecks: true, noUnusedLocals: true

## Static Analysis Commands (/rev runs these directly)

### TypeScript null check (catches nullable dereferences at compile time)
```bash
npx tsc --noEmit --strictNullChecks
```

Stricter, when reviewing against the **typescript** language skill's T1 profile
(`../../../../development/languages/typescript/SKILL.md`) — flags the same defects its
checked-in tsconfig would:
```bash
npx tsc --noEmit --strict --noUncheckedIndexedAccess --exactOptionalPropertyTypes
```

### ESLint
```bash
npx eslint src/ --max-warnings 0
```

### Floating-promise spot-check (the highest-value async bug class)
If the repo's ESLint config lacks type-aware rules, impose them for the review pass —
`@typescript-eslint/no-floating-promises` and `no-misused-promises` need type information,
so run the repo's lint with a temporary flat-config extension or, cheaper, grep candidate
sites and check each by hand:
```bash
grep -rnE '^\s*[a-zA-Z_$][\w.$]*\((.*)\)\s*;\s*$' --include='*.ts' src/ | grep -viE 'await|return|void |=>|\.then|\.catch'
```
Every hit that calls an async function without `await`/`void`/`.catch` is a finding; a
missing promise-rules setup in an application repo is itself a warning (the ready-made config:
`../../../../development/languages/typescript/references/templates.md`).

### Dependency vulnerabilities
```bash
npm audit
# or
pnpm audit
```

## Nullable Dereference Detection (CRITICAL)

### Dangerous Patterns — Flag as BLOCKING

| Pattern | Risk | Fix |
|---------|------|-----|
| `response.data.field` without null check | TypeError if data is undefined | `expect(response.data).toBeDefined()` first |
| `document.querySelector('.x').textContent` | null if element not found | `const el = ...; expect(el).not.toBeNull(); el!.textContent` |
| `array.find(fn).property` | `find()` returns `undefined` if not found | Guard with null check or `expect` |
| `obj[key].method()` | undefined if key missing | Check key exists first |
| `JSON.parse(body).field` | throws on invalid JSON | Wrap in try/catch or validate first |
| `ref.current.focus()` | ref.current is null before mount | Guard with `if (ref.current)` |

### Correct Pattern
```typescript
// BAD — TypeError if response.data is undefined
expect(response.data.name).toBe("test");

// GOOD — null-safe with clear assertion
expect(response.data).toBeDefined();
expect(response.data!.name).toBe("test");

// For non-test code — use optional chaining
const name = response.data?.name ?? "default";
```

### How to Detect
1. **Manual grep** during Pass 2: search for `response.data.`, `.find(`, `.querySelector(` without null guards
2. **Run `tsc --strictNullChecks`** — catches at compile time if tsconfig doesn't have it enabled
3. **ESLint rule**: `@typescript-eslint/no-non-null-assertion` warns on `!` usage (helps find places where devs suppress checks)

## TypeScript/React/Angular Code Quality Checklist

- [ ] No ESLint errors
- [ ] TypeScript strict mode — no `any` types (prefer `unknown`)
- [ ] Accessibility (WCAG 2.1 AA) — alt text, keyboard nav, ARIA, contrast
- [ ] Memoization (useMemo, useCallback) only where a measurement asked for it
- [ ] No prop drilling (>3 levels -> use Context/Zustand/NgRx)
- [ ] Named exports only (no default exports)
- [ ] `const`/`let` only (never `var`)
- [ ] `===`/`!==` only (never `==`/`!=`)
- [ ] Errors thrown as Error instances (never strings)
- [ ] Interfaces preferred over type aliases for object shapes
- [ ] Array syntax `T[]` for simple types, `Array<T>` for complex
- [ ] No leading/trailing underscores for private (use TS `private`)
- [ ] Acronyms treated as words: `loadHttpUrl` not `loadHTTPURL`
- [ ] Component files <200 lines
- [ ] No `eval()` or dynamic code evaluation
- [ ] No prototype manipulation

## Accessibility (WCAG 2.1 AA)

### Required Checks
- [ ] Alt text on all images
- [ ] Keyboard navigation works
- [ ] Color contrast (4.5:1 minimum)
- [ ] Focus indicators visible
- [ ] ARIA labels where needed
- [ ] Form labels present

### Common Violations
| Issue | Fix |
|-------|-----|
| Missing alt text | Add descriptive alt="" |
| No keyboard access | Add tabIndex or use button |
| Poor contrast | Adjust colors to 4.5:1 |
| Missing focus style | Add :focus-visible styles |

## Code Smells (Frontend-Specific)

| Smell | Detection | Action |
|-------|-----------|--------|
| Prop Drilling | Props passed through 3+ levels | Use Context or Zustand |
| Inline Objects | Objects in JSX props | Extract to a constant; memoise only where a profile shows the re-render matters |
| Missing Keys | No key on list items | Add stable unique keys |
| any Type | Explicit any usage | Define proper types / use unknown |
| Large Components | >200 lines | Split into smaller components |

## Image Element Completeness

When reviewing `<img>` elements:
- [ ] `loading="lazy"` present on below-fold images
- [ ] `decoding="async"` present alongside lazy loading
- [ ] `alt` attribute present (accessibility)
- [ ] Responsive image attributes (`srcset`, `sizes`) used where appropriate

## Visual Inspection (MCP Browser Tools)

This agent can visually verify accessibility and code quality using Playwright:

| Action | Tool | Use Case |
|--------|------|----------|
| Navigate | `playwright_navigate` | Open pages for review |
| Screenshot | `playwright_screenshot` | Capture UI for analysis |
| Inspect HTML | `playwright_get_visible_html` | Analyze DOM structure, ARIA |
| Read Text | `playwright_get_visible_text` | Verify content rendering |
| Console Logs | `playwright_console_logs` | Check for JS errors/warnings |
| Device Preview | `playwright_resize` | Test responsive layouts |

### Accessibility Audit Workflow
1. Navigate to page
2. Get HTML structure -> Analyze semantic markup
3. Screenshot -> Check color contrast visually
4. Resize to mobile -> Verify touch targets
5. Check console for accessibility warnings

## Related references

- `lens-frontend.md`: the questions for a change to a user interface or to JavaScript on a server, by area:
  the browser, rendering and speed, state and effects for React, Angular and Vue, accessibility, TypeScript,
  Node.js as a server, React Native, tests.
- `node-diagnostics.md`: the Node.js and TypeScript commands as typed.

## Related Skills

- **frontend-developer**: React/TypeScript best practices
- **frontend-tester**: Test quality review, coverage analysis
- **secops-engineer**: Security review, XSS/CSP validation
- **solution-architect**: Component architecture validation
