---
name: attack
description: Implement the agreed change, use frontend or backend specialists and independent correctness and scope reviews, run unit tests, and report commit readiness. Invoke explicitly after agreeing on a solution.
---

# Attack

Implement the agreed solution within the conversation and repository constraints. Clarify an ambiguous target before editing. Never commit, push or deploy.

Bare `$attack` implements only the agreed task or package. If the authorized scope is unclear, ask before editing. Never infer approval for the entire plan.

## Check scope

Confirm the change is necessary. For a code review fix, check whether this branch introduced the issue. If it already exists on the comparison base and fixing it is outside the branch's purpose, explain why and stop implementation.

Do not write, run or delegate browser tests. List any needed browser checks in the report. `$validate` is an optional follow-up.

## Coordinate

- Own scope, integration and verification. For each assignment, start a fresh agent in the [named role](../instructions/delegation.md#choose-roles). Provide only the issue, acceptance criteria, relevant files or references, constraints and bounded task.
- Parallelize only disjoint edits. Give an indivisible change to the specialist responsible for its main behavior. Preserve unrelated work.
- Substitute a fresh generic agent only for an unavailable role. Keep the same task and limits and report the substitution. If delegation is unavailable, implement directly, perform separate self-reviews and disclose the lack of independent review.
- Monitor workers and interrupt scope drift or retry loops. Retry only with new evidence or a changed approach. Report specific blockers and continue independent work.

## Implement and review

1. Assign UI work to `frontend` and logic, APIs and persistence to `backend`. Request the smallest complete change using existing patterns. Avoid unrelated cleanup, speculative abstractions and unnecessary dependencies.
   - For bugs, reuse or write a focused unit regression test when practical, low-cost and permitted. Confirm it fails for the expected reason before editing the implementation and passes after the fix.
   - For refactors, use existing tests or small characterization checks to capture observable behavior before editing and verify it stays the same afterward. Keep intentional behavior changes separate.
   - If a pre-check is impractical or unauthorized, report the gap and use the best permitted alternative.
2. Integrate the changes. Assign independent, read-only reviews to `behavior_validator` for correctness and regressions and `change_auditor` for scope and complexity. Add `security_reviewer` for sensitive changes. Supply the original requirements and actual changes without the implementers' conclusions.
3. Verify findings against the code. Assign justified, in-scope corrections to a fresh `frontend` or `backend` agent and recheck affected behavior. If a fix causes a regression, reassess the approach before patching further. Avoid cosmetic churn and open-ended review cycles.

## Verify and report

- Run relevant unit tests on the final changes. Report results and distinguish confirmed pre-existing failures from unknown causes.
- Summarize changes, review findings, resolutions and remaining risks. List each changed file with lines added and deleted.
- List outstanding browser workflows and expected outcomes. State which changes are ready to commit and which material gaps limit that judgment, even when unit tests pass. If ready, suggest a short commit message per affected repository.
