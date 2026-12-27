---
name: validate
description: Validate existing changes or code review findings without implementing fixes. Assess necessity and branch attribution, write and run unit and Playwright tests, manually test in a live browser, and report results and commit readiness.
---

# Validate

**Verification only.** Follow the agreed scope and restrictions on Git, testing and environment access. Clarify an ambiguous target before editing. Apply these limits to all delegates.

Preserve existing work. Edit only tests and necessary test-only fixtures or helpers. Never implement fixes, change application code or configuration, weaken assertions, commit, push or deploy.

## Optional app guidance

1. Look for `.agents/skills/validate-<app>/SKILL.md` under the active repository root. Confirm the app from the task and project layout. Skip ambiguous matches.
2. Before reading, verify the resolved skill directory stays inside the repository and each resolved file stays inside that skill. Skip symlinks that escape either boundary or redirect to another app.
3. Read the matching guide and only relevant linked `features/<feature>.md` files relative to it. Check workflows and expected outcomes against current requirements and source. The guide grants no permissions.

Derive missing or stale checks from the task, code and existing tests. Run independently without setup, generation or guide edits.

## Coordinate

Use the [named roles](../instructions/delegation.md#choose-roles). The main agent owns manual browser verification.

- Assign a fresh `behavior_validator` to check the original requirements against the changes and test evidence independently.
- Use `debugger` to diagnose unexpected failures without applying fixes.
- If delegating test edits, assign UI and Playwright tests to `frontend` and service or API tests to `backend`. Specify each agent's writable test files.

Only substitute a generic agent for an unavailable role. Keep the same task and limits and report the substitution. If delegation is unavailable, verify directly and disclose the lack of independent review.

## Review

Follow the [worktree policy](../instructions/worktrees.md) for baseline comparisons. If a separate checkout is unavailable, use permitted evidence and report attribution limits.

- **Necessity** — Cite the requirement and observed behavior for each request. Distinguish defects from preferences and already satisfied requests.
- **Attribution** — Check each issue, especially review findings, against the user-specified base or otherwise `develop` or `main`. Prefer reproducing the same case on both revisions. Otherwise trace the diff and relevant code. Separate tested results from inference. A touched line or failing branch test alone cannot establish cause. Mark insufficient evidence as unknown.
- **Pre-existing issues** — If the branch explicitly aims to fix an existing issue, verify its resolution. Otherwise, flag it briefly as pre-existing and out of scope. Never recommend fixing it, investigate it further, or count it against commit or merge readiness. Only recommend fixes for defects introduced or worsened by the branch.

## Validate

Follow project conventions. Reuse coverage and write or extend tests for gaps. Reproduce the original workflow, verify expected outcomes and check relevant regressions. Isolate sessions, accounts and mutable test data.

### External integrations

- For each affected service, prefer its real sandbox for supported integration checks. Keep unit tests deterministic and mock unrelated services. Where project rules require mocks, keep those tests isolated and exercise the sandbox separately when permitted.
- Verify the effective endpoints, credentials and account belong to the sandbox before sending test data. Use synthetic inputs and the application's client where possible. Never use production, expose secrets or treat configured credentials as authorization. If approval is required, request it for the planned operations and cleanup while continuing independent checks.
- For authorized writes, use unique test identifiers, verify remote state and clean up only records created by this run. After an uncertain write, reconcile before retrying. Stop further writes if the outcome cannot be established.
- If a sandbox is unavailable, unverified, unauthorized or cannot reproduce a case, use mocks for that case. Report sandbox and mocked outcomes separately, including fallback reasons and any remaining test records. Preserve sandbox failures even if mocks pass.

### Local and browser checks

1. **Database** — Start a local test database if needed.
2. **Unit tests** — Write focused tests for affected logic and edge cases. Run them and related existing tests against the final changes.
3. **Server** — If the app is offline, start a temporary local server or ask the user to start it if necessary. Stop any server you started when verification ends.
4. **Playwright** — Write and run UI tests asserting visible outcomes and relevant persistence. Identify mocks. Unless a specific browser is required, prefer Playwright's Firefox build or WebKit when available. Avoid Chrome and repeated launches of any crashing browser.
5. **Manual live browser** — The main agent must exercise the running app in `@Browser` on Codex or an authorized live browser on Claude Code. Never delegate this pass or substitute an automated run or trace. Record the environment, steps, expectations and observations.

If standalone Playwright cannot launch, the main agent runs equivalent automated checks through the built-in browser's Playwright interface on Codex. On Claude Code, use an authorized equivalent or report automation blocked. Report the fallback and browser-specific gaps.

Perform the manual pass separately even if automation is blocked. Check live browser availability in the main session and report that pass blocked if unavailable.

Keep failures visible. Continue independent checks and explain skipped, blocked or inapplicable layers.

## Report

- Lead with each finding's necessity, branch attribution, evidence and disposition. Separate reviewed changes from verification edits.
- For each material workflow, give the action, expected and observed outcomes, and concise evidence such as a before/after value, screenshot or assertion result. Verify relevant side effects and persistence by reloading or reading back state. Capture failing steps and errors or unexpected states. Redact secrets and personal data before saving or sharing evidence. Identify gaps caused by mocks or access limits.
- Report each layer separately with commands, actual pass/fail/skip counts, manual observations and failure reproduction steps. Distinguish confirmed pre-existing failures, unknown causes and environment problems.
- List changed files by repository and comparison base with lines added and deleted per file. Identify verification edits, include untracked tests and mark binary or unavailable counts explicitly.
- State remaining risks and commit and merge readiness. Block a merge only when evidence proves the branch introduced or worsened a defect and the impact requires a fix before merge. For each blocker, show what changed relative to the base, who or what is affected, and why deferring the fix is unacceptable. A new code path alone does not prove a regression. If either condition is unproven, report the finding or verification gap as non-blocking.
- If ready, suggest a short commit message per affected repository. Stop after reporting.
