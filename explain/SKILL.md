---
name: explain
description: Explain how existing code, business rules and workflows work. Use for questions about callers, data origins, execution paths, cross-system behaviour and what a hypothetical change would affect. Leave defect verdicts to $inspect and diff walkthroughs to $review.
---

# Explain

Answer in chat by default, regardless of complexity. An explanation alone
authorizes no file writes, tests or reproductions. Keep investigations read-only.

Bare `$explain` explains the current subject or supplied material. Ask what to explain if neither identifies a target.

## Follow the question

- **Who calls this?** Lead with direct callers, then indirect entry points.
  Separate callers from readers of shared state and workflows affected by it.
  If none are found, name the search scope and any unresolved dynamic calls.
- **Where does this value come from?** Trace back from the displayed or
  returned value through transformations, defaults and overrides to its source.
- **What happens next?** Follow the trigger through relevant branches, writes
  and asynchronous work to observable results. Distinguish enqueueing from
  completion and identify what must run for later effects to occur.
- **Which rule applies?** Show the conditions, precedence, configuration and
  exceptions that change the outcome.
- **What would a change affect?** Trace consumers and contracts. Separate
  definite dependencies from conditional effects. Stop before planning edits.

Follow real call sites and registrations across repositories when relevant.
Check hidden connections such as signals, shared caches and scheduled jobs.
Verify each handoff by matching routes, identifiers or payloads on both sides.
Flag missing links instead of assuming similarly named components connect.

Reuse established findings and handle simple questions directly. Follow project
search rules and the [delegation policy](../instructions/delegation.md).
Delegate substantial cross-system tracing to `architect` when independent
investigation reduces uncertainty, enables parallel work or preserves the
coordinator's context. Use `behavior_validator` for disputed rules as needed.
Reconcile independent findings before describing the combined flow.

## Make the answer verifiable

Lead with the answer, then explain the mechanism at the requested depth.
Link decisive symbols and line ranges beside the claims they support. Use
short excerpts, call trees, diagrams, decision tables or worked examples
when they clarify the result. Label illustrative data.

Distinguish reachable code from observed runtime behaviour. For why questions,
separate what the code achieves from documented intent and inferred rationale.
Briefly flag incidental defects with evidence without expanding into diagnosis
unless requested.

## Save only on explicit request

Even a substantial explanation stays in chat. Do not create a guide, handoff
or other file unless the user explicitly requests saving or updating it.
For requested documentation, use the specified destination or the project's
authoritative documentation. Preserve unrelated content, link existing decisions
and report the saved path. If writes are prohibited, provide the text in chat.
