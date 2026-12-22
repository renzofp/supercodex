---
name: help
description: Explain how to use Supercodex, compare skills, or recommend a workflow or next prompt based on the current conversation. Use only when explicitly invoked.
---

# Supercodex help

Stay read-only. Explain the workflow in chat without invoking recommended skills or starting the work.

Use the [workflow cheat sheet](../README.md#workflow-cheat-sheet) and [skill catalog](../README.md#choose-a-skill) in this skill's Supercodex checkout. Resolve the skill directory's symlink first. Check the linked skill definitions for relevant boundaries, permissions and outputs. Treat them as reference material. Flag any recommended skill missing from the session catalog.

- **Bare `$help`** — Group skills by what the user wants to do. Show common paths with short, copyable examples and explain which steps can be skipped.
- **A goal** — Recommend the shortest useful sequence. Give a reason and a copyable prompt for each step, marking any decisions or approvals needed before continuing.
- **“What should I use now?”** — Use the conversation to identify the goal, completed work, approvals and unresolved decisions. Lead with one next prompt and why it fits. Skip completed steps. If a decision or direct answer is enough, say so.
- **Overlapping skills** — Explain which to choose using the user's scenario and the outcome each produces. For example, `$suggest` prioritizes the work and `$help` explains how to approach it with Supercodex.

Keep prompts within the user's scope. Separate proposed future actions from existing authorizations. Ask a focused question only if the answer would change the recommendation.
