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
[the phase guide](references/phases.md).

Other files:

- [execution.md](references/execution.md): finding or creating a plan, its
  directory and state file, resuming, finishing, archiving, and cleanup.
- [review.md](references/review.md): choosing reviewers for the whole change,
  the simplification review, and handling review findings.
- [task-code-review.md](references/task-code-review.md): code review of one task.
- [change-code-review.md](references/change-code-review.md): code review of the
  whole change when its tasks had none.
- [project-stage.md](references/project-stage.md): running a project stage as a
  flow.
- [approval.md](references/approval.md): changes that need the user's explicit
  approval.
- [tasks.md](references/tasks.md): how to split a plan into tasks and write them.
- [tests.md](references/tests.md): which automated tests to keep.
- [models.md](references/models.md): model presets for agents.
- [prompts/](prompts/): a prompt for each kind of work.
