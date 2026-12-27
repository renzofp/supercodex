---
name: domain-modeling
description: Resolve project terminology, maintain glossaries and architecture decision records, or check or refresh existing terms and decisions.
---

# Domain Modeling

`$domain-modeling` alone resolves terminology in the current discussion. Record
terms and decisions as they settle. For implicit terminology questions, answer
in chat unless documentation was requested. Reading a glossary alone does not
invoke this skill.

Read the active project's AGENTS.md and shared agreements. Resolve skill references here
and source/documentation paths in that project. Use its existing authoritative
documentation.

## Existing terms and decisions

For `check` and `refresh`, limit work to existing glossary entries and decision
records. Compare them with agreed definitions, decisions and actual usage in
code and docs. Implementation differences alone cannot establish changed intent.

- `$domain-modeling check` reports inconsistencies, evidence and unresolved
  questions without editing.
- `$domain-modeling refresh` corrects outdated facts, references and wording
  only where evidence supports the edit. Preserve decision history and ask
  before changing agreed meaning or intent.

Stop after the requested mode. File creation and inline recording below apply
only to the default workflow.

## File structure

Most repos have a single context:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map
points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Follow project rules and existing documentation paths. Link to decisions in the
authoritative register. Where permitted and no destination exists, create
`GLOSSARY.md` when the first term is resolved and `docs/adr/` when the first ADR
is needed.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`,
call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to
mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're
saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

Test domain relationships with concrete edge cases that clarify the boundaries
between concepts.

### Cross-reference with code

Check straightforward claims directly. For complex questions, use `architect`
to trace boundaries between domains or `behavior_validator` to check
a disputed business rule against actual callers. Keep these assignments read-only.
If unavailable, check directly. The main agent owns terminology and document edits.

When the user states how something works, check whether the code agrees. If you find a
contradiction, surface it: "Your code cancels entire Orders, but you just said partial
cancellation is possible. Which is right?"

### Update GLOSSARY.md inline

Record each term as soon as it is resolved using [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).
Keep implementation details and decisions, specs and scratch notes out of the glossary.

### Offer ADRs sparingly

Apply the three-part decision test in [ADR-FORMAT.md](./ADR-FORMAT.md).
