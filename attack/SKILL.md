---
name: attack
description: Implement the agreed change, delegate when useful or required, review according to risk, run unit tests and report commit readiness. Invoke explicitly after agreeing on a solution.
---

# Attack

Implement the agreed solution within the conversation and repository constraints. Clarify an ambiguous target before editing. Never commit, push or deploy.

Bare `$attack` implements only the agreed task or package. If the authorized scope is unclear, ask before editing. Never infer approval for the entire plan.

## Check scope

Confirm the change is necessary. For a code review fix, check whether this branch introduced the issue. If it already exists on the comparison base and fixing it is outside the branch's purpose, explain why and stop implementation.

Do not write, run or delegate browser tests. List any needed browser checks in the report. `$validate` is an optional follow-up.

## Coordinator context

Before editing, including each correction, check how much of the coordinator's
usable context window is occupied. Recheck after substantial context growth.
At **50% used or more** (50% remaining or less), delegate implementation.
Use the host's current percentage or divide active tokens by the session's
usable window. Never substitute cumulative usage or the model's advertised maximum.

If usage is unavailable, do not invent a percentage. Delegate when the host
warns of context pressure or earlier requirements are repeatedly lost.
Otherwise follow the usual delegation policy.

When this safeguard applies, use a fresh worker without inherited conversation
history. Give a concise brief under the [delegation policy](../instructions/delegation.md#choose-roles).
Retain supervision, integration and verification. If no such worker is available,
defer edits, report the blocker and continue safe independent work.

## Implement and review

1. Implement directly by default. Follow the [delegation policy](../instructions/delegation.md) when specialist help adds value or delegation is required. When delegating, use `frontend` for UI and `backend` for logic, APIs and persistence. Keep indivisible changes with the owner of the main behavior. Make the smallest complete change using existing patterns. Preserve unrelated work and avoid speculative abstractions and unnecessary dependencies.
   - For bugs, reuse or write a focused unit regression test when practical, low-cost and permitted. Confirm it fails for the expected reason before editing the implementation and passes after the fix.
   - For refactors, use existing tests or small characterization checks to capture observable behavior before editing and verify it stays the same afterward. Keep intentional behavior changes separate.
   - If a pre-check is impractical or unauthorized, report the gap and use the best permitted alternative.
2. Integrate and self-review every change. Apply all [required independent reviews](../instructions/delegation.md#review-and-integrate) based on actual risk.
3. Verify findings against the code. Recheck [coordinator context](#coordinator-context) before justified, in-scope fixes. Reuse the original worker when appropriate. Recheck affected behavior and reassess risk. If a fix causes a regression, reassess the approach before patching further. Avoid cosmetic churn and open-ended review cycles.

## Verify and report

- Run relevant permitted unit tests on the final changes. Report results and distinguish confirmed pre-existing failures from unknown causes.
- Summarize changes, review findings, resolutions and remaining risks.
- List outstanding browser workflows and expected outcomes. State which changes are ready to commit and which material gaps limit that judgment, even when unit tests pass. If ready, suggest a short commit message per affected repository.
