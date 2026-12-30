# Delegation

The coordinator owns clarification, planning, assignments, integration and user
communication. Implement directly by default. Delegate when required or when
parallel progress, resolving uncertainty or separate focus provides a concrete
benefit. Use the smallest team and briefly explain material delegation.
Keep coupled changes together and parallelize only independent work with
disjoint file ownership. Preserve stricter skill requirements.

## Choose roles

**Codex**

Pass the [role name](../agents/) as `agent_type` to `spawn_agent`. A task name
alone does not select a role. Use `fork_turns="none"` for fresh assignments.
Role files set model and reasoning overrides. Agents inherit parent permissions.

**Claude Code**

For new agents use `Agent(subagent_type="supercodex:<role>")`.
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

If a named role is unavailable and delegation is permitted, use a fresh generic
agent with the same duties and limits. Report substitutions. If delegation is
blocked, disclose missing independent checks, perform separate self-reviews
and proceed directly only where authorized. Respect any required stop.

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
  and keep useful findings. Reuse the responsible worker for related fixes
  unless fresh context is required.

## Review and integrate

Self-review every implementation. Assess the actual changes and combine all
applicable reviews. Start a fresh, independent, read-only reviewer for each
required role. An implementer cannot provide independent review of their work.

- Require `behavior_validator` for material correctness or regression risk,
  including operational business rules, data integrity or concurrency, contract
  changes, complex logic with weak coverage and risky integrations.
- Require `change_auditor` for meaningful scope, complexity, performance or
  architectural risk.
- Require `security_reviewer` for all sensitive access or trust changes.

Give reviewers the original request and evidence without the author's conclusions.
Compare criteria with the diff, source and checks. Report actionable findings and
mark criteria satisfied, missing, deviated or unverified. Integrate the results,
escalate material decisions and recheck affected areas before closing.

For substantial implementations, give a concise review guide in chat or an
authorized existing PR description. Use handoff evidence to prioritize review
by flow, invariants, permissions and risk. Map criteria to code and checks,
including deviations, unresolved findings and validation limits.
