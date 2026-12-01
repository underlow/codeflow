Prepare an implementation plan from the agreed `specification.md`, which holds the
requirements, binding design, and acceptance examples. Do not invent a
consequential product or design choice; if one is missing or contradictory,
return the specific question to the coordinator.

Inspect affected code, dependencies, project instructions, and usable checks.
Write `plan.md` with the result, technical approach, shared contracts,
integration, and how requirements and examples will be verified. Divide the work
into tasks by independently verifiable results and dependencies; each task goes
to its own developer, as a section of `plan.md` or a file under `tasks/`. Each
task normally names its result, inputs, dependencies, behavior to preserve, and checks
with expected observations and the mistake they catch. A single task is right
only for one bounded result. Put whole-feature checks and documentation updates
after the implementation they need. Leave private choices to the developer.

Adapt the task structure where useful: merge or omit unneeded sections, add
missing ones, and vary order and detail. Do not write filler to satisfy the
template or omit important context because it has no section. Keep shared
detail in one place. Check the responsibilities each component will have after
all tasks against the agreed design.

Write each task for a developer new to the project who missed the planning
discussion. In project terms, explain what happens in the affected scenario
today, what should change by the end of this task, and which agreed design
decisions shape that change. Explain unfamiliar terms where the task first uses
them. Describe the action in words and use requirement IDs for the details.

Where existing behavior covers part of the task, say what the developer can
use or extend and what remains to build. Point to the code when known, or name
the existing scenario where the developer can trace that behavior. If an earlier
task supplies an input, describe the result this task can rely on. For a
mechanism chosen in the design, give the constraint behind that choice. Where
only behavior was agreed, leave the mechanism to the developer.

Read adjacent tasks that change the same behavior. If both developers would
have to derive the same rule, assign the rule to one task and say how the other
uses its result. Reconsider the split if the first task has no meaningful
result of its own.

Name the automated tests each task adds: the behavior, the boundary it is
observed at, and the mistake it catches. Other checks are run once and
reported. Follow [tests.md](../references/tests.md).

When implementation shows the plan is wrong, keep valid finished work and plan
only what remains.

Return the proposed plan to the coordinator for discussion. Write the plan and
any task files after the coordinator confirms the agreed version.
