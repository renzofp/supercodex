---
name: correct
description: Investigate why an assistant mistake happened, identify recurring mistakes, or simplify ineffective instructions. Use for diagnosis and prevention, not routine requests to revise an answer.
---

# Correct

Adapted from [Lauren Tan (@poteto)'s Correct skill](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md).

## Investigate read-only

`$correct` alone investigates the most recent relevant assistant mistake in this
conversation. Use the narrowest scope that answers the request. If the target is unclear,
ask which incident, history range or instruction set to examine.

- **Specific correction** — Compare what happened with what the user expected.
  Identify the decision that led to the mistake and what was known then.
- **Recurring mistakes** — Examine only authorized history in scope, including
  relevant chats when available. Report how you selected it, how many conversations
  and turns you reviewed and any coverage limits. Cite two independent incidents
  with the same cause before calling a pattern recurring. Count retries, duplicate
  records and retellings of one incident once.
- **Instruction hygiene** — Trace which instructions apply, where they load and
  which take precedence. Flag conflicts, duplication, obsolete rules and advice
  already enforced elsewhere. Preserve meaningful exceptions.

Separate bugs from preferences and project conventions. Keep fixes local unless
the user confirms broader intent. Check whether an existing rule was missing,
unavailable at the decision point, ambiguous, overridden or simply ignored.
Distinguish evidence from hypotheses. Check later fixes and current safeguards.
Recommend changes only for remaining gaps. If none warrant a durable change,
say so and stop.

## Propose prevention

Choose the smallest effective option in this order.

1. Use an existing architectural boundary or type to exclude invalid states.
2. For mechanically detectable violations, recommend lint or CI enforcement.
   Leave its implementation for separate work.
3. For observable behavior, propose a focused regression test.
4. For judgment calls, clarify the instruction at the point of use or propose
   independent review. Prefer removing or consolidating weak rules over adding
   another reminder.

Show the evidence, likely cause, proposed change, tradeoffs and verification
steps. Cite verified target paths. Otherwise, name the component and flag
what remains unknown. For instructions, show the exact wording to replace or
remove. Wait for explicit approval of the proposal before making any changes.
Invocation alone grants no write access.

## Verify approved changes

Apply only the approved scope. Where permitted, replay the past mistake and
check a valid case that must still work. For guidance, walk through both
decisions and label this as a walkthrough. Report changes, actual checks,
results and remaining uncertainty. Never automatically commit changes or
maintain a persistent correction log.
