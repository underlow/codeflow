# Tasks

A task is one planned assignment for one developer: the smallest piece of work
that can be done and checked independently. It usually takes at most one day
for a developer who knows the code, two at most. This estimate only helps split
the work; do not report it to the user or write it into documents. If a task cannot be made that
small, the user decides whether to split it differently or keep it. A piece
without a verifiable result of its own is not independent; merge it into the
task that gives it one.

Draw task boundaries by results and dependencies, not by files. One plan file
does not make one task. Tasks may be numbered sections of `plan.md` or files
under `tasks/`.

## Write for a developer who missed the planning

The developer has only the documents, not the conversation. In project terms,
explain what happens in the affected scenario today, what should change by the
end of this task, and which agreed decisions shape that change. Explain
unfamiliar terms where the task first uses them. Do not rely on names,
shorthand, or conclusions that exist only in the conversation or the planner's
head; if the developer needs it, write it or point to the exact section that
records it. Describe the action in words and use requirement IDs for details.

Where existing behavior covers part of the task, say what the developer can
use or extend and what remains to build. Point to the code when known, or name
the existing scenario where the developer can trace that behavior. If an
earlier task supplies an input, describe the result this task can rely on. For
a mechanism chosen in the design, give the constraint behind that choice. Where
only behavior was agreed, leave the mechanism to the developer. File paths are
starting points, not a complete list. Do not prescribe pseudocode, private
helpers, signatures, or test bodies unless the design decided them.

A task normally names:

1. Result: what must be true afterwards, with requirement IDs.
2. Inputs: documents, current behavior, or earlier results it needs.
3. Work: what it delivers and how it joins the rest.
4. Behavior to preserve.
5. Verification: what to observe and where, setup it needs, and the harmful
   mistake it catches. Name the automated tests the task adds: the behavior,
   the boundary it is observed at, and the mistake it catches; follow
   [tests.md](tests.md). Other checks are run once and reported.

Merge or omit unneeded sections, add missing ones, and vary order and detail.
Do not write filler to satisfy the template or omit important context because
it has no section. Keep shared detail in one place.

## Rules several tasks share

When several tasks must enforce the same rule, reuse the mechanism that already
enforces it. If they need a new one, assign it to the first task that uses it
in a working scenario; the other tasks state what behavior they rely on and
mark the dependency. Read adjacent tasks that change the same behavior and
check what result one hands to the next.

## The plan as a whole

Every required result is assigned; every task has its inputs before it starts;
tasks that agree on shared data or behavior describe the same thing; the tasks
together deliver the feature through its real entry points. Read the tasks
together and compare the responsibilities each component ends up with against
the agreed design. Whole-feature checks and documentation updates come after
the implementation they need; checks spanning several tasks go in `plan.md`.
