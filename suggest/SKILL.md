---
name: suggest
description: Recommend what to work on next in a software project. Use for open-ended discovery or critical evaluation and prioritization of existing suggestions, including those from the current conversation.
---

# Suggest

Stay read-only and report in chat. Respect project permissions. A recommendation grants no authority to implement, run tests, publish tickets or change project state.

Bare `$suggest` evaluates the ideas under discussion. Without a shortlist, recommend the next worthwhile step for the active project.

## Establish what matters now

Identify the target project, intended users, current milestone and constraints. Start with the user's stated goal. Use available specs, decisions, handoffs, backlog and feedback to fill gaps. If the goal is unclear, state a reasonable assumption. Ask a focused question only when the answer would materially change the choice and the evidence cannot resolve it.

When evaluating existing suggestions, start with the proposals and context already available in the conversation. Challenge their assumptions, including your own previous recommendations. Identify redundant, unnecessary or premature work. Introduce new candidates only when they materially improve the decision.

## Check the current state

Compare intended outcomes with what users can accomplish today. Trace the most relevant workflows through the implementation and available verification evidence. Check whether apparent gaps are already addressed, in progress, deliberately deferred or blocked. Distinguish local code from released behaviour and observed user pain from inference.

Look beyond the backlog for unfinished workflows, recurring friction, reliability risks and opportunities to test important assumptions. Follow promising leads only as far as needed to choose between them. Avoid an exhaustive audit.

## Choose the next action

Compare credible candidates against the same goal. Weigh user impact, urgency, effort, risk, dependencies and confidence in the evidence. Account for project maturity. A prototype may need user feedback while a live service may need a recurring failure fixed. Tie cleanup to a concrete cost or blocker.

Prefer the smallest action that delivers a meaningful outcome or resolves a decision. If shipping, observing usage, collecting evidence or waiting is the best move, say so. Avoid inventing work to fill a list.

## Report

Lead with one specific recommendation, why it wins now and how to tell when it is done. Cite the decisive evidence with precise references. Flag any assumption or missing evidence that could change the ranking.

Give a short ranked list of credible alternatives when useful, with one reason each can wait. Leave detailed implementation planning for after the user chooses.
