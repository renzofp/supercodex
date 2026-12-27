# Supercodex

Supercodex provides skills, shared instructions and specialist roles that Codex
and Claude Code use for work in other repositories. Start with the [skill catalog](../README.md#choose-a-skill)
to trace a workflow or the [maintenance rules](../AGENTS.md) to change one.

## Where behavior lives

- Each `<skill>/SKILL.md` defines its workflow. The adjacent `agents/openai.yaml`
  controls presentation and invocation policy. Keep the folder name, frontmatter
  and catalog aligned. [Third-party adaptations](../third-party-skills/) keep
  their upstream credits and licenses.
- [Working agreements](../instructions/working-agreements.md) apply across
  skills. The active project owns permissions, source and saved work. Resolve
  skill dependencies relative to the skill and project files from the target root.
- [Delegation](../instructions/delegation.md) defines assignments and reviews.
  [Role definitions](../agents/) set specialist instructions and Codex model
  choices. Claude roles inherit the session model.
- [Claude guidance](../instructions/claude.md) covers command names, instruction
  conflicts and delegation on that host. Codex syntax (`$name`) is canonical in
  shared files and becomes `/supercodex:name` on Claude.

## How context flows

The coordinator [checks each project's map](../instructions/working-agreements.md#project-documentation)
before project-specific work, reuses it while unchanged in the chat and
[passes relevant findings](../instructions/delegation.md#assign-and-supervise)
to each subagent. Subagents consult the map only for gaps or conflicting
evidence. Verify claims against current files. A missing map never blocks work.
[`$context`](../context/SKILL.md) provides deeper orientation. Only `$context refresh`
or an explicit request to save or update the map permits writing it.

## Example workflow

[`$plan`](../plan/SKILL.md) defines work packages. Implementation needs separate
authorization. [`$attack`](../attack/SKILL.md) coordinates edits, independent
reviews and unit tests. [`$validate`](../validate/SKILL.md) checks behavior,
including browser workflows where applicable, without applying product fixes.
[`$overnight`](../overnight/SKILL.md) runs both phases and uses the target
project's [handoff](../instructions/working-agreements.md#living-handoffs)
to track whether the one allowed correction round has been used.

## Installation

[`install.sh`](../install.sh) serves both hosts. Top-level skills are discovered.
Adaptations must be listed in `third_party_skills`.

- **Codex (default).** Adds shared policy references to global guidance.
  `link_item` links skill directories, so edits take effect without reinstalling.
  `install_agent` copies role files and tracks hashes in `.supercodex-agents`.
  After role changes, [rerun the installer and restart Codex](../README.md#installation).
- **Claude Code (`--claude`, used alone).** [`install.py`](../claude/install.py)
  checks for conflicting links, then publishes a personal plugin and an ownership
  record. [`generate.py`](../claude/generate.py) renders wrappers that read the
  policies and workflows from this checkout, so body edits need only a fresh
  session. Reinstall after moving the checkout or changing metadata, the skill
  list, roles or the generator. New roles must be classified in `ROLE_TOOLS`.
  Never edit the generated plugin. See [updates and recovery](../claude/README.md).

[Tests](../tests/README.md) cover both installers and skill discovery.
