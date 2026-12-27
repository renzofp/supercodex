---
name: review
description: Create, check or refresh a Markdown guide for reviewing a change in an IDE. Use when the user wants a guide to the diff, caller impact, side effects and where to focus review time.
---

# Review

Help a human understand the change alongside the full IDE diff. Prioritize decisions that deserve scrutiny even when the code is correct. Review priority is independent of defect severity and merge readiness.

Inspect read-only except for the requested guide. Respect project restrictions. Leave source, Git state, ignore rules and external systems untouched. Do not run tests or reproductions or publish a review.

- `$review` generates the IDE guide. In implicit use, write only when the user requests a guide. Answer questions and requests for findings alone in chat.
- `$review check` checks the guide against the current diff, callers and contracts. Report omitted changes, stale excerpts or links, misplaced priorities and topics that need reopening, with evidence in chat. Stop without writing or changing review progress.
- `$review refresh` updates the matching guide as described below.

For check and refresh, locate the existing guide before choosing the comparison. Use the specified or previously established path, otherwise look in the project root and legacy `.supercodex/reviews/` directory. If no matching guide exists, report the gap and suggest `$review`. Stop without creating a guide.

## Establish the comparison

Honor explicit scope first, including supplied diffs, PRs, ranges, committed-only or local changes. For check and refresh, retain the guide's comparison scope unless the user changes it. When no scope is set, use the current branch and its known PR target, then local `develop` or `main`. For Git branches compare the merge base to the reviewed tip (`git diff base...HEAD` when reviewing HEAD). If Git is unavailable or prohibited, use supplied evidence and state limits. Ask only if the target or comparison remains ambiguous.

For the default comparison, include uncommitted changes attributable to the active task in this conversation, including staged, unstaged and new files. Separate them from committed changes. Use the conversation and current content to establish attribution down to individual hunks in mixed files. Exclude unrelated or uncertain changes and flag material uncertainty. Without attributable work, use committed changes only.

Record repository, branch, base ref, comparison commit and reviewed tip with resolvable IDs. Give file count and additions/deletions split by production and tests where available. Read any previous guide before writing.

## Decide what deserves attention

- Start with the user's goal or ticket and the previous behavior. Trace the changed path from real entry points through direct and indirect callers to observable results. Check relevant unchanged dependencies such as signals, overrides, shared queries, jobs and external consumers. Distinguish verified paths from possible ones.
- Rank by consequence and reach. Consider data loss, external effects, permissions, failure recovery, concurrency, transaction boundaries, frequency and how hard mistakes are to detect or reverse. A single irreversible write may outrank a widely used helper. Avoid guessing traffic or treating diff size as risk.
- Group by behavioral decision across files. Explain enough domain context to follow the flow. Use a short call tree when it clarifies hidden effects. Identify behavior outside the stated goal without assuming it is a bug.

## Write for a split editor

Start with a brief explanation of what used to happen, what happens now and why. Give a prioritized Markdown task list with stable, descriptive review topics. For large changes suggest what to read in roughly 5, 15 and 30 minutes. Keep small changes proportionate.

For each important decision:

- Link to the current source relative to the guide's directory. Include the exact symbol and line range in visible text for IDEs without line navigation. Verify paths and positions. For deleted code cite the prior revision and location.
- Show the decisive change inline. Use a short actual unified `diff` hunk for edits, paired **Before** and **After** excerpts for rewrites, or a focused excerpt and its call site for new logic. For removals show the previous code and what now handles its responsibility. Copy from the compared revisions. Label omissions outside fences, keep separated excerpts separate and redact secrets. Never invent missing code.
- Explain why this deserves attention, which callers or workflows are affected, what could go wrong and what to verify. Give concrete review questions tied to inputs, invariants or side effects. Link decisive test assertions and distinguish coverage inferred from source from observed results.

Finish with what can be skimmed and why, plus material gaps. Avoid reproducing the whole patch or repeating the checklist in prose.

## Save and refresh

For `$review refresh`, update the existing file in place, including a legacy guide. Move it only on explicit request and rebase relative links if the location changes.

For bare `$review`, save `<branch-slug>.md` directly in the target project's root unless the user specifies another path. Sanitize the branch into a single filename. If the destination is absent, use a matching legacy guide as the starting point, rebase relative links and leave the original intact.

Check for collisions and never overwrite an unrelated file. Flag an unignored output. If writing is prohibited, provide the guide in chat.

On reruns compare the prior tip with the current tip, check for base changes and reassess included local edits even if the tip is unchanged. For `since last review`, lead with the delta and refresh affected sections in place. Preserve human notes and checked items for unchanged behavior. Reopen affected topics when callers, dependencies, contracts or implementation change and explain why. Label removed topics and keep their notes. Never mark an item reviewed on the human's behalf. If history or a prior snapshot is missing, state the gap and use a full comparison. Preserve uncertain progress as needing confirmation.

In chat link the guide, name the first places to read and mention significant reopened items or limitations. Keep the walkthrough in the file.
