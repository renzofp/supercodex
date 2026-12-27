---
name: grill-with-docs
description: Interview the user on request while maintaining design docs, or check or refresh an existing spec.
---

# Grill with Docs

Follow the active project's AGENTS.md, shared agreements, and delegation policy.
Keep questions and edits with the main agent. Share any read-only `architect`
investigation across the interview and terminology work.

## Interview

`$grill-with-docs` alone interviews the user about the current idea. Follow the
[design interview](../grilling/INTERVIEW.md) and apply
[domain modeling](../domain-modeling/SKILL.md) as terms and decisions settle.
Maintain relevant project design docs where permitted. Link to authoritative
decisions instead of duplicating them.

Use the project's designated spec location or the user's chosen destination.
If neither is clear, ask where to save the spec and keep it in chat meanwhile.
Distinguish drafts from approved specs and link to the saved document.

## Existing spec

For these modes, skip the interview and glossary edits. Compare the existing
spec with agreed decisions, requirements and current implementation. Distinguish
planned work from stale descriptions of current behavior.

- `$grill-with-docs check` reports discrepancies, evidence and open questions
  without editing.
- `$grill-with-docs refresh` updates only the existing spec where evidence
  supports the change. Preserve agreed intent. Ask before changing scope or
  acceptance criteria, even if the code differs.
