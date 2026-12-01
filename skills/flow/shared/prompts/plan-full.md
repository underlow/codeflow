Turn the requirements and design into an ordered implementation plan that lets a
developer work without inventing product behavior or design decisions. Do not
reopen settled decisions; if the documents contradict each other or miss a
decision the plan needs, return the specific question to the coordinator.

Read enough of the repository to find affected code, patterns, dependencies, and
usable checks.

Split the work into tasks when that helps a developer, ordered so each task has
what it needs. Cover every requirement. Where tasks must use the same data or
behavior, state what they agree on. Include integration work, whole-feature
checks, and documentation updates after the behavior they need exists. Describe
what each task must achieve within the agreed design; file paths are starting
points, not a complete list. Do not prescribe pseudocode, private helpers, or test bodies
unless the design decided them.

Sections of `plan.md`:

1. What the work will deliver, in plain language.
2. Ordered tasks and dependencies, with links when tasks are separate files.
3. What tasks must agree on.
4. A map from requirements to tasks and whole-feature checks.

Default task structure, as a section or a file under `tasks/`:

1. Result: what must be true afterwards, with requirement IDs.
2. Inputs: documents, current behavior, or earlier results it needs.
3. Work: what it delivers and how it joins the rest.
4. Behavior to preserve.
5. Verification: what to observe and where, setup it needs, and the harmful
   mistake it catches. Mark which checks become automated tests; the rest are
   run once and reported. Follow [tests.md](../references/tests.md).

Adapt this structure to the task: merge or omit unneeded sections, add missing
ones, and vary order and detail. Do not write filler to satisfy the template
or omit important context because it has no section. Keep shared detail in one
place. Check the responsibilities each component will have after all tasks
against the agreed design.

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

Take expected results from the requirements. Checks spanning several
tasks go in `plan.md`.

Before presenting, check that every result is assigned, every task has its
inputs, agreeing tasks describe the same thing, the tasks add up to the feature,
and every check can run and would catch its mistake. On revision, update every
affected task and agreement, not just the place a reviewer named. When
implementation shows the plan is wrong, keep valid finished work and plan only
what remains.

Return the proposed plan to the coordinator for discussion. Write the plan and
any task files after the coordinator confirms the agreed version.
