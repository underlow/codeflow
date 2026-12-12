---
name: flow
description: Plan, develop, and review a change with phase guidance, fresh agents, and resumable work across Git worktrees.
---

Run the flow with the argument supplied after `$flow` (or the skill selection).
An empty argument means offer unfinished plans or start a new flow.
A new flow starts with the problem step; choose the profile only after it.

Use Codex's native subagent tools for fresh planning, implementation, and independent
review agents. Start the planner without forking the conversation history.

Start with [the coordinator instructions](references/coordinator.md) and
[the phase guide](references/phases.md). Consult the relevant section of
[workspace and resume rules](references/execution.md) when resolving a request,
managing the checkout or state, resuming, or delivering. Before
assigning a reviewer, read the guide for that review:
[review.md](references/review.md) for the whole-change and document reviews,
[task-code-review.md](references/task-code-review.md) for the task code review.
