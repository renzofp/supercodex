---
name: overnight
description: Run $attack and $validate unattended after agreeing on a solution. Invoke explicitly to implement, verify, fix confirmed findings and recheck the result.
---

# Overnight

Read [`$attack`](../attack/SKILL.md) and [`$validate`](../validate/SKILL.md) directly. The coordinator runs both phases using each skill's constraints, named roles and fallbacks. Do not spawn another team around them.

Bare `$overnight` starts or resumes only the clearly identified, authorized task. If the scope or acceptance criteria are missing, report what is needed and stop before editing.

## Start or resume

Follow the [worktree policy](../instructions/worktrees.md). Unattended operation grants no permission to create or remove worktrees. Defer work requiring unapproved isolation.

Start or resume the [living handoff](../instructions/working-agreements.md#living-handoffs) before implementation. The coordinator updates it from each phase report before continuing automatically. Record the single correction round as started before dispatching corrective edits. On interruption, reconcile partial work and verify it without starting a new round. If the allowance cannot be established, defer corrections. Resuming never resets that limit.

## Unattended operation

Apply these rules in every phase and include them in every assignment.

- Assume the user is away. Send progress updates and continue without asking whether to proceed. Subagents return blockers to the coordinator.
- Resolve questions from the conversation, agreed requirements and repository evidence. For routine choices, follow existing patterns and choose the smallest reversible option.
- If the target remains ambiguous or a decision would change scope or agreed behavior, defer affected edits and record the decision needed.
- Prefer authorized alternatives when an action requires user input. Respect mandatory approvals and denials. Silence grants no permission.
- Continue independent work, including reviews and tests of completed changes. Finish when the workflow is complete or no authorized work remains.

## Run the phases

1. Run `$attack` with `frontend` or `backend` for implementation and unit tests. Use independent `behavior_validator` and `change_auditor` reviews, plus `security_reviewer` for sensitive changes. Keep browser work out of implementation.
2. Run `$validate` against the original acceptance criteria with a fresh `behavior_validator`. Use `debugger` for unexpected failures. The main agent performs manual browser checks. Never apply application fixes during verification.
3. Only for confirmed unmet requirements or regressions introduced by the change, rerun `$attack` with findings, evidence and reproduction steps. Preserve verification tests. Exclude unrelated defects, speculative fixes and environment failures.
4. After corrections, rerun `$validate` on affected workflows and relevant regressions. Report remaining failures without starting another correction round.

## Report

Combine both skills' reports with one consolidated list of every file changed across all phases. Separate initial findings from final results, identify fixes and unresolved items, and assess the final code's commit readiness. Include material assumptions, deferred work, verification gaps and the exact input needed to resume.
