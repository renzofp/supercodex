# Design interview

Build an actionable specification. Map in-scope decisions and their prerequisites
as a **design tree**. Reuse settled decisions and look up facts you can verify
before asking the user to decide.

In each **round**, ask only questions whose prerequisites are settled (the **frontier**).
If many are ready, ask a manageable group, prioritizing blockers. Briefly name
what remains and carry it forward.

Number each question and recommend an answer the user can accept with "yes".
Group tightly coupled choices in one recommendation, making each default visible
and individually overridable. Ask separate questions for independent decisions.
Wait for the user's answers, keep unanswered choices open and recompute the frontier.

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
is unavailable, investigate directly. Pending research blocks only questions
that depend on it. The main agent conducts the interview and asks the user to decide.

Resolve blocking decisions before requesting approval. Present a concise specification
covering the objective, acceptance criteria, scope and non-goals, constraints, settled
decisions, important scenarios, validation and remaining unknowns. Separate verified
facts from assumptions. Identify blockers and give each nonblocking unknown a safe
assumption or follow-up.

Ask the user to confirm the spec and revise as needed. Approval grants no additional
execution permissions. Follow the calling skill's guidance on where to keep the spec.
