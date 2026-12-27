# Supercodex on Claude Code

Keep the active project as the working directory. Check its applicable CLAUDE.md
and AGENTS.md files, including instructions scoped to the files you touch. Honor
both where compatible. If instructions conflict, follow the higher-priority
instruction and pause only unresolved work. Never edit instructions, settings
or permissions to resolve a conflict.

## Workflow references

- Show Supercodex commands in chat and help examples as `/supercodex:<name>`.
  For example, `$context refresh` becomes `/supercodex:context refresh`.
  Preserve arguments, literal paths, filenames and Codex metadata templates
  such as `$validate-<app>` in `agents/openai.yaml`.
- In help, check availability against registered slash commands when possible.
  The automatic skill list omits manual commands. Absence from that list alone
  does not mean a command is missing.
- A reference or recommendation never starts a manual workflow. When the user
  explicitly requests a compound workflow, read its linked component files
  directly. For example, overnight uses attack and validate, and grill-with-docs
  uses the internal interview guide and domain-modeling. Apply each component's limits within that
  request. Do not require separate slash commands or enable automatic invocation.
- Resolve relative links from the original files in this checkout. Use the
  active project for source, maps, plans, handoffs and app validation guides.
  Write the map only for `/supercodex:context refresh` or an explicit request
  to save or update it.

## Delegation

Use the [shared role table](delegation.md#choose-roles). Pass the active project
and its restrictions with each assignment. Give read-only roles the evidence
from authorized commands they cannot run with Read, Glob and Grep. If a role
is unavailable, follow the workflow's fallback and disclose the substitution
or missing independent review.
