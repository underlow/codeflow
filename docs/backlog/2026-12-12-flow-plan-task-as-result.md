# Flow plans describe each task as a result and a check of it
Type: research | Status: open

## Observed signal
In the flow change on branch `flow/task-code-review-quality`, the plan's task
"one brief rule for every agent" (`docs/plans/completed/2026-12-12-task-code-review-quality/plan.md`,
task 2.1) listed the files and sections to edit. Its checks confirmed those
edits. The same rule, what to give an agent, was also written in three places
the task did not name: `shared/references/coordinator.md` "To an agent" and
both `SKILL.md` files under `skills/flow/`. After the task changed one copy, the
copies contradicted each other. Four plan reviews did not catch it; the task
code review after implementation did. The developer brief said to change
nothing outside the named sections, so the developer could not fix it.

## Hypothesis
Plans miss places like this because a task names where to edit, not what must
be true afterwards across the repository, and the plan review checks the plan
against `problem.md`, not against the repository.

Proposal, not agreed:
- `skills/flow/shared/prompts/plan.md` and `skills/flow/shared/references/tasks.md`:
  a task states its result across the repository and a check of that result;
  places to edit are known examples, not the boundary.
- `skills/flow/shared/prompts/review-plan.md`: for each rule or behavior the
  plan changes, the reviewer searches the repository for every place that
  states or uses it.
- A check that needs judgment goes to a reviewer, not to `grep`.

## Missing evidence
Whether the miss repeats in other plans; whether a result-shaped task leads
developers to change more than the task needs.

## Check
Take earlier flow plans, rewrite a few tasks as results with checks, and see
whether a plan reviewer with the revised prompt finds places the original plan
missed, without the tasks growing beyond their goal.
