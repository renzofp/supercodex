# Delegation

The coordinator owns clarification, planning, assignments, integration and user
communication. Explain why delegation helps. Keep coupled changes together and
parallelize only independent work with disjoint file ownership.

## Choose roles

**Codex**

Pass the [role name](../agents/) as `agent_type` to `spawn_agent`. A task name
alone does not select a role. Use `fork_turns="none"` for fresh assignments.
Role files set model and reasoning overrides. Agents inherit parent permissions.

**Claude Code**

Use a fresh `Agent(subagent_type="supercodex:<role>")` call for each assignment.
Replace `<role>` with the exact name below. Follow the [Claude guidance](claude.md).

**Shared roles**

| Task | Role |
| --- | --- |
| Cross-cutting design | `architect` |
| Failure diagnosis | `debugger` |
| UI changes | `frontend` |
| Business logic, APIs and persistence | `backend` |
| Requirements and regression review | `behavior_validator` |
| Scope, complexity, workarounds and cost | `change_auditor` |
| Sensitive access or trust changes | `security_reviewer` |

Use only relevant roles. For substantive implementation, use a fresh independent
`behavior_validator`. Add an independent scope review when warranted or required
by the skill. Use `security_reviewer` for all sensitive trust or access changes.
Trivial edits need no separate review.

If a role is unavailable, substitute a generic agent only when delegation is
permitted. Preserve scope and report substitutions. If delegation is restricted,
state the limitation and proceed directly where authorized.

## Assign and supervise

- Give each agent the checkout, task, file ownership, references, interfaces,
  dependencies, approved criteria, applicable project restrictions, permitted
  checks and expected output.
  Ordinary tasks need no separate interview or spec.
- The coordinator handles the skill's [project map check](working-agreements.md#project-documentation)
  and passes relevant findings in each assignment. Subagents consult the map
  only if the supplied context is insufficient or conflicts with current evidence.
- Include the [comment ban](working-agreements.md#code-comments) in every editing
  assignment, including fresh and fallback agents. Delegates cannot expand scope,
  delegate further, or create or remove [worktrees](worktrees.md).
- Continue independent work while monitoring progress. Redirect drift and stalls.
  Retry only with new evidence or a changed approach. Stop unproductive work
  and keep useful findings.

## Review and integrate

Give reviewers the original request and evidence without the author's conclusions.
Compare criteria with the diff, source and checks. Report actionable findings and
mark criteria satisfied, missing, deviated or unverified. Integrate the results,
escalate material decisions and recheck affected areas before closing.

For substantial implementations, give a concise review guide in chat or an
authorized existing PR description. Use handoff evidence to prioritize review
by flow, invariants, permissions and risk. Map criteria to code and checks,
including deviations, unresolved findings and validation limits.
