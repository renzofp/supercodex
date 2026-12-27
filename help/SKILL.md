---
name: help
description: Choose a Supercodex workflow or next prompt, explain its permissions and outputs, or check installation health without making changes.
---

# Supercodex help

Stay read-only. Answer in chat without starting the recommended work. Resolve
the skill symlink to find this checkout. Use the [workflow examples](../README.md#workflow-cheat-sheet)
and [catalog](../README.md#choose-a-skill). Read relevant definitions as
references for permissions, operations and outputs.

- **Bare `$help`** — In a fresh conversation introduce the common tasks with short examples. During an active task lead with the next useful prompt, using decisions and work already completed. If no skill is needed, say so.
- **A goal or comparison** — Explain which output fits, what gets saved or run, and which approvals are needed. Give the shortest useful sequence, one copyable prompt per step. Skip completed steps.
- **Operations** — Explain the bare default. Recommend `check` for a read-only assessment or `refresh` for an update only where supported. Use `$inspect` for rule compliance and the public interview commands for design questions.

For availability, distinguish registered commands, files on disk and the
automatic catalog. Explicit-only skills can be absent from the latter. Report
missing commands only with evidence. An installed file alone cannot prove a
command is enabled or works. Flag unknowns without guessing.

## `$help check`

Inspect the requested host or the active host by default. Use only authorized
read-only evidence. Do not treat this checkout as the target project when checking a different project. Do not run installers, launch hosts or agents, change
settings, write files or request broader access for this check.

1. Compare the catalog with source skills, metadata and invocation policies.
   Check the shared policy files and internal interview reference. Look for
   obsolete commands, duplicate names and broken links.
2. For Codex, compare user skill links with this checkout, installed role
   copies with source and the effective global guidance with the expected
   policy references. Respect `CODEX_HOME` for roles and guidance.
3. For Claude, compare accessible wrappers with current names, descriptions,
   invocation flags and source paths, allowing for host syntax. Check role
   names and ownership information where available. Distinguish stale
   generated metadata from workflow bodies read directly at invocation.
4. Summarize verified, missing, stale and unverified items by host. Give
   counts with their scope and the smallest corrective action. Redact private
   configuration. Never claim a live invocation succeeded based on files.
