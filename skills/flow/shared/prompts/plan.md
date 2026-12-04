Turn the agreed documents into an ordered implementation plan that lets each
developer work without inventing product behavior or design decisions. Write
the tasks as described in [tasks.md](../references/tasks.md).

Inputs by profile:

- `feature`: `problem.md` and `specification.md`, which holds the
  requirements, binding design, and acceptance examples.
- `small`: only `problem.md`. The plan carries the requirements, the technical
  approach, and one task; the coordinator writes it and settles consequential
  choices with the user unless they were delegated. If the work needs more
  than one task, a new boundary between components, or a change listed in
  [approval.md](../references/approval.md), it is a `feature`: tell the user
  and switch.

Do not reopen settled decisions. If the documents contradict each other or miss
a decision the plan needs, return the specific question to the coordinator.
Return a task that cannot be made small enough as a question as well.

Inspect affected code, patterns, dependencies, project instructions, and usable
checks; decide routine details from existing patterns.

`plan.md` holds:

1. What the work will deliver, in plain language, and the technical approach.
2. For `small` only: requirements with R IDs (observable behavior, relevant
   failures and boundaries, compatibility, behavior to preserve) and acceptance
   examples with A IDs (R IDs, initial state, action, expected result).
3. Ordered tasks and dependencies, with links when tasks are separate files.
4. What tasks must agree on.
5. A map from requirements to tasks and whole-feature checks.

Before presenting, check the plan against [tasks.md](../references/tasks.md)
and that every check can run and would catch its mistake. Return the proposed
plan for discussion; write the plan and any task files only after the agreed
version is confirmed. On revision, update every affected task and agreement,
not just the place a reviewer named. When implementation shows the plan is
wrong, keep valid finished work and plan only what remains.
