---
name: validate
description: Verify current changes against requirements without product fixes. Run applicable tests and manual checks, or use check for a read-only assessment of existing evidence.
---

# Validate

**Verification only.** Follow the agreed scope and restrictions on Git, testing and environment access. Clarify an ambiguous target before editing. Apply these limits to all delegates.

Preserve existing work. Edit only tests and necessary test-only fixtures or helpers. Never implement fixes, change application code or configuration, weaken assertions, commit, push or deploy.

## Operations

- Bare `$validate` verifies the current implementation against agreed requirements. Identify the intended change before starting.
- `$validate existing tests only` runs only permitted existing tests. Report the results and gaps, then stop. Skip test authoring and separate live checks.
- `$validate check` assesses coverage without execution. Read applicable guides, source, assertions and available results. Map requirements to evidence, distinguishing existing coverage from observed passes. Report missing cases, stale results and the smallest verification needed. Stop before test authoring, execution, browser or service access, writes or handoffs. Apply these limits to delegates too.

## Optional app guidance

1. Look for `.agents/skills/validate-<app>/SKILL.md` under the active repository root. Confirm the app from the task and project layout. Skip ambiguous matches.
2. Before reading, verify the resolved skill directory stays inside the repository and each resolved file stays inside that skill. Skip symlinks that escape either boundary or redirect to another app.
3. Read the matching guide and only relevant linked `features/<feature>.md` files relative to it. Check workflows and expected outcomes against current requirements and source. The guide grants no permissions.

Derive missing or stale checks from the task, code and existing tests. Run independently without setup, generation or guide edits.

## Coordinate

Use the [named roles and fallback rules](../instructions/delegation.md#choose-roles).

- Assign a fresh `behavior_validator` to check the original requirements against the changes and test evidence independently.
- Use `debugger` to diagnose unexpected failures without applying fixes.
- If delegating test edits, assign UI and Playwright tests to `frontend` and service or API tests to `backend`. Specify each agent's writable test files.

Only substitute a generic agent for an unavailable role. If delegation is unavailable, verify directly and disclose the lack of independent review.

## Review

Follow the [worktree policy](../instructions/worktrees.md) for baseline comparisons. If a separate checkout is unavailable, use permitted evidence and report attribution limits.

- **Necessity** — Cite the requirement and observed behavior for each request. Distinguish defects from preferences and already satisfied requests.
- **Attribution** — Check each issue, especially review findings, against the [comparison base](../instructions/working-agreements.md#comparison-base). Prefer reproducing the same case on both revisions. Otherwise trace the diff and relevant code. Separate tested results from inference. A touched line or failing branch test alone cannot establish cause. Mark insufficient evidence as unknown.
- **Pre-existing issues** — Verify defects the branch aims to fix against the agreed criteria. Flag unrelated pre-existing issues briefly and exclude them from further investigation, recommendations and readiness decisions.

## Validate

Follow project conventions. Reuse coverage and write or extend tests for gaps. Reproduce the original workflow, verify expected outcomes and check relevant regressions. Isolate sessions, accounts and mutable test data.

### External integrations

- For each affected service, prefer its real sandbox for supported integration checks. Keep unit tests deterministic and mock unrelated services. Where project rules require mocks, keep those tests isolated and exercise the sandbox separately when permitted.
- Verify the effective endpoints, credentials and account belong to the sandbox before sending test data. Use synthetic inputs and the application's client where possible. Never use production, expose secrets or treat configured credentials as authorization. If approval is required, request it for the planned operations and cleanup while continuing independent checks.
- For authorized writes, use unique test identifiers, verify remote state and clean up only records created by this run. After an uncertain write, reconcile before retrying. Stop further writes if the outcome cannot be established.
- If a sandbox is unavailable, unverified, unauthorized or cannot reproduce a case, use mocks for that case. Report sandbox and mocked outcomes separately, including fallback reasons and any remaining test records. Preserve sandbox failures even if mocks pass.

### Local and browser checks

Select checks for the affected surface. For example, exercise CLI inputs and exit codes or API contracts directly. Steps 4–5 and their fallback apply only to browser workflows. Bound startup waits and clean up only resources created by this run, even on failure.

1. **Database** — Start a local test database if needed and authorized.
2. **Unit tests** — Write focused tests for affected logic and edge cases. Run them and related existing tests against the final changes.
3. **Server** — If the app is offline, start a temporary local server or ask the user to start it if necessary. Stop any server you started when verification ends.
4. **Playwright** — Write and run UI tests asserting visible outcomes and relevant persistence. Identify mocks. Unless a specific browser is required, prefer Playwright's Firefox build or WebKit when available. Avoid Chrome and repeated launches of any crashing browser.
5. **Manual live browser** — The main agent must exercise the running app in `@Browser` on Codex or an authorized live browser on Claude Code. Never delegate this pass or substitute an automated run or trace. Record the environment, steps, expectations and observations.

If standalone Playwright cannot launch, the main agent runs equivalent automated checks through the built-in browser's Playwright interface on Codex. On Claude Code, use an authorized equivalent or report automation blocked. Report the fallback and browser-specific gaps.

Perform the manual pass separately even if automation is blocked. Check live browser availability in the main session and report that pass blocked if unavailable.

Keep failures visible. Continue independent checks and explain why any applicable checks were skipped or blocked.

## Report

- Lead with each finding's necessity, branch attribution, evidence and disposition. Separate reviewed changes from verification edits.
- For each material workflow, give the action, expected and observed outcomes, and concise evidence such as a before/after value, screenshot or assertion result. Verify relevant side effects and persistence by reloading or reading back state. Capture failing steps and errors or unexpected states. Redact secrets and personal data before saving or sharing evidence. Identify gaps caused by mocks or access limits.
- Report each applicable layer separately with commands, actual pass/fail/skip counts, manual observations and failure reproduction steps. Distinguish confirmed pre-existing failures, unknown causes and environment problems.
- List every changed file by repository and comparison base, including untracked tests. Identify verification edits and flag any gaps in the list or unknown bases. Include lines added and deleted per file only when requested or useful, marking binary or unavailable counts explicitly.
- State remaining risks and commit and merge readiness. A failed mandatory requirement blocks completion even if it also fails on the base. Mark readiness unverified when required evidence is missing. Separately, block on regressions only when evidence proves the branch introduced or worsened a defect requiring a fix before merge. For each blocker, show what changed relative to the base, who or what is affected, and why deferring the fix is unacceptable. A new code path alone does not prove a regression. Keep unproven regressions separate from acceptance failures.
- If ready, suggest a short commit message per affected repository only when requested or useful. Stop after reporting.
