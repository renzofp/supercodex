---
name: context
description: Get up to speed on a project's purpose, architecture, workflows and current state, or maintain its project map. Use for project orientation in a fresh or returning chat. Leave questions about a specific caller or rule to $explain.
---

# Project context

Resolve the target from the request, conversation and working directory. In a
workspace with several projects, ask which one if the target is unclear. Apply
its instructions and resolve project paths from its root.

**`$context` is read-only.** A project name or focus narrows the briefing.
Only `$context refresh` or an explicit request to save or update the project map
authorizes writing it. Respect read-only requests even during a refresh.
Neither mode starts services, runs tests or resumes work from a handoff.

## Get oriented

Start with the [project map](../instructions/working-agreements.md#project-documentation)
if present. Follow relevant links in the README, specs, decisions and glossary.
Use a matching handoff for recent work. Read selectively and reuse what this
chat already established. A missing map doesn't block orientation.

Check the main claims against current entry points, registrations and callers.
Trace a representative workflow through its owners, data stores and external
boundaries. Follow the project's search rules and stop when you can explain how
the parts fit together. Flag stale guidance, planned features and gaps in the
evidence. Local code alone cannot establish what is deployed.

Give a short briefing with the project's purpose, current state, key components,
critical rules and where to start reading for the requested focus. Link decisive
files and symbols. If orientation prepares another requested task, carry the
context into that task and surface only what affects it.

## Refresh the map

Update the project's designated map or use `.supercodex/context.md` when none
is specified. Write only that file inside the target project. Leave existing
READMEs, architecture docs and handoffs intact. If writing is prohibited,
give the proposed map in chat.

Aim for 1,000 tokens or fewer when creating or refreshing the map. Keep
essential information even if the map runs longer. Never pad a shorter map.
Capture the durable parts of the briefing. Use relative links to source entry
points, contracts and authoritative docs instead of repeating details. Keep
task progress in handoffs. Omit secrets and machine-specific paths.

Read the existing map before editing. Correct verified drift, preserve unrelated
notes and leave unchanged content alone. Check that local links resolve. Report
the path, material changes or no change, and anything you couldn't verify.
