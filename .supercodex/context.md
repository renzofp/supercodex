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

## Choosing an operation

The [catalog](../README.md#choose-a-skill) lists 15 public skills. Nine allow
automatic selection. The six explicit commands can be absent from the automatic
list. [`$help check`](../help/SKILL.md) assesses installation evidence without
launching or repairing either host.

[Bare commands](../instructions/working-agreements.md#skill-operations) use the
current task and project. Where supported, `check` reports gaps without writes
or execution, and `refresh` updates an artifact in place. Only `$context refresh`
can create a missing target during refresh. See [saved files](../README.md#what-gets-saved).

[`$inspect`](../inspect/SKILL.md#project-rules) flags relevant rule violations
during ordinary investigations and audits compliance on request. It replaces
`$recheck`. [`$grill-me`](../third-party-skills/grill-me/SKILL.md) and
[`$grill-with-docs`](../third-party-skills/grill-with-docs/SKILL.md) share an
[internal interview guide](../third-party-skills/grilling/INTERVIEW.md).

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
Use `$validate check` to assess existing evidence without running tests.
[`$overnight`](../overnight/SKILL.md) runs both phases and uses the target
project's [handoff](../instructions/working-agreements.md#living-handoffs)
to track whether the one allowed correction round has been used.

## Installation

[`install.sh`](../install.sh) serves both hosts. Top-level skills are discovered.
Adaptations must be listed in `third_party_skills`.

- **Codex (default).** Adds shared policy references to global guidance.
  `link_item` links skill directories, so edits take effect without reinstalling.
  `install_agent` copies role files and tracks hashes in `.supercodex-agents`.
  After role or skill inventory changes, [reinstall and restart Codex](../README.md#installation).
  `retire_skill_link` removes known obsolete links once replacements are installed.
- **Claude Code (`--claude`, used alone).** [`install.py`](../claude/install.py)
  checks for conflicting links, then publishes a personal plugin and an ownership
  record. [`generate.py`](../claude/generate.py) renders wrappers that read the
  policies and workflows from this checkout, so body edits need only a fresh
  session. Reinstall after moving the checkout or changing metadata, the skill
  list, roles or the generator. New roles must be classified in `ROLE_TOOLS`.
  Never edit the generated plugin. See [updates and recovery](../claude/README.md).

[Tests](../tests/README.md) cover both installers and skill discovery.
[`CatalogTests`](../tests/test_codex_install.py) checks the README against public
commands, invocation policies and supported operations.
