---
name: grilling
description: Interview the user to stress-test a plan or design when explicitly requested, directly or through grill-me or grill-with-docs. Incidental mentions of grilling do not invoke this workflow.
---

Build an actionable specification. Map in-scope decisions and their prerequisites
as a **design tree**.

In each **round**, ask every question whose prerequisites are settled (the **frontier**).
Number each question and recommend an answer that the user can accept with "yes".
Wait for the user's answers, then recompute the frontier for the next round.

Use this format:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Check simple facts directly. When substantial research warrants delegation, select
`architect` for dependencies and tradeoffs or `debugger` for disputed
failure causes. Keep research read-only and follow project search rules. If a role
is unavailable, investigate directly. Only defer questions that depend on pending
research. The main agent conducts the interview and asks the user to decide.

Resolve blocking decisions before requesting approval. Present a concise specification
covering the objective, acceptance criteria, scope and non-goals, constraints, settled
decisions, important scenarios, validation and remaining unknowns. Separate verified
facts from assumptions. Identify blockers and give each nonblocking unknown a safe
assumption or follow-up.

Ask the user to confirm the spec and revise as needed. Approval grants no additional
execution permissions. Keep grill-me specs in chat. Save requested documentation in the
project's authoritative location and link to it instead of duplicating it.
