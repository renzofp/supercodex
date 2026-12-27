# Working agreements

Follow explicit user directions and the active project's restrictions. Shared
files grant no extra permissions and do not change the active project.

- Make the smallest complete change. Reuse local patterns and preserve unrelated work.
- Stay in the current checkout. [Worktree creation and removal](worktrees.md)
  each require explicit user approval.
- Add dependencies, change the environment or access external systems only when
  the request requires it.

## Skill operations

For a bare command, use the most recent relevant subject, supplied material and
active project. Reuse settled decisions. Ask one focused question only when a
necessary target is missing or ambiguous. Never infer permission from context.

A leading `check` or `refresh` selects that operation where supported, on
either host. Keep any following target in scope. Never treat a read-only
request as permission to run the default or write files. If the requested
operation is unsupported, explain the closest safe option.

- **Default** performs the skill's primary task within its normal permissions.
- **check** compares existing work with current evidence. Report discrepancies,
  gaps and proposed corrections in chat. Keep every step and delegate read-only.
  No handoff writes, project execution, tests, reproductions or repairs.
- **refresh** reconciles the named artifact in place. Preserve valid content,
  human notes, approvals and unrelated work. Flag disputed intent instead of
  copying implementation drift into requirements. Report changes and gaps.
  If the target is missing, suggest the creation command unless the skill
  explicitly supports creation on refresh.

## Code comments

No agent may add or rewrite comments in code, tests, scripts or configuration.
This includes inline, block and documentation comments, TODOs and commented-out
code. Preserve existing comments on retained code. Use clear names and structure,
explain decisions in chat and check the final changes for new comments.

## Comparison base

For branch comparisons use the requested base, then the known PR target,
then the appropriate local `develop` or `main`. If ambiguous or inaccessible,
report attribution as unknown. Respect project Git restrictions.

## Tests and checks

- Match checks to scope. Run full suites or repeat checks only for a concrete reason.
- Add tests when requested or needed for meaningful regressions or nontrivial
  behavior. Exercise actual interfaces without duplicating implementation logic.
- When fixes are authorized, correct failures introduced by the change without
  weakening assertions or behavior. Report unrelated failures and leave
  environment repair out of scope.

## Scope and reporting

- Handle simple questions and obvious edits directly. Follow the
  [delegation policy](delegation.md) for substantive work.
- Document material changes to behavior, setup or policy and work that needs
  resuming. Prefer short updates to existing documents.
- Report changes, exact checks and results. Distinguish what was configured,
  what ran and what was verified end to end. Flag unverified assumptions and
  explain any checks that could not run.

## Living handoffs

Use one handoff per `$overnight` run or substantial task where losing context
would mean repeating work. Skip routine checks and small fixes outside `$overnight`.

- Only the coordinator updates the handoff. Reuse the project's task or progress
  entry, otherwise use `.supercodex/handoffs/<task-id>.md` with a unique task ID.
- Start with the goal and constraints. Update after milestones, when blocked and
  before pausing or finishing. Replace stale details with current status, work
  done, checks and gaps, blockers and the next authorized action. Link specs
  and decisions. Skip the running log.
- On resume, compare the handoff with current instructions, files and evidence.
  It grants no new permissions.
- Mark completed work and report the path. If writing is prohibited, give the
  checkpoint in chat and say it was not saved.

## User input during implementation

- For substantial interactive work, show the first meaningful change and invite
  feedback before expanding it. State assumptions and continue on routine,
  reversible details.
- Ask before material changes to behavior, business rules, architecture, database
  design or scope, or choices that risk significant rework. Group questions,
  give options and recommend one. Subagents route decisions to the coordinator.
- Pause only affected work and continue independent authorized tasks. Silence
  never grants approval. Reopen settled decisions only with new evidence.
  In unattended runs, defer unresolved decisions as [specified](../overnight/SKILL.md).

## Project documentation

Before project-specific work, every Supercodex skill must read the project's
designated map (default `.supercodex/context.md` at the project root) if present.
This applies even to small tasks and familiar projects. Check each project as
it enters scope. Reuse an unchanged map already read in this chat.

Use the map to locate relevant code and docs. Verify claims against current
files before relying on them. If the map is missing, continue without it.
Only `$context refresh` or an explicit user request to save or update the map
permits writing it.

When substantial work needs more project context, automatically use
[`$context`](../context/SKILL.md) in read-only mode. Orient silently and
surface only task-relevant findings, contradictions or blockers. Give a
briefing when the user invokes `$context` explicitly.

Resolve source, glossaries, specs, decisions and handoffs from the active project
root. Keep each in its authoritative location. Resolve skill dependencies and
format references relative to the skill itself.
