# Project stage integration

## Select the stage

A project document and stage ID supply the stage's problem or desired work, its
goal, and relevant project context as input to an ordinary flow. If the ID is
missing, let the user choose a stage. A description file with `Project:` and
`Stage:` fields also identifies one; check that the selection is still current.

Project documents live at `docs/projects/<slug>.md`, or `<slug>/project.md` in
the older directory form, and move under `docs/projects/completed/` when
archived. If a saved project path is missing, check the other location before
treating it as lost. Viewing archived results does not reopen a project; reopening
goes through the project skill first.

Before starting, look for flows for the same stage in every worktree, including
archived plans under `docs/plans/completed/`, older completions at their original
paths, and cancelled flows, and compare their contracts or outcomes with the
current stage goal, not just the IDs. Resume unfinished work instead of
duplicating it. If the stage is already complete, show its outcome and ask
whether the user wants to inspect it or reopen the work. Reopened work is a new
flow that references the earlier result in its `problem.md`; never rewrite
a finished flow or silently restart a cancelled one. A materially different goal
needs a new stage ID agreed in the project plan first.

## Verify premises

The stage text is input to the problem step, not a verified claim: evaluate it
there like any request. Also check that the stage's required earlier results
exist in this checkout. An agreed no-change conclusion completes the flow
without implementation or review. If the result affects later stages, explain
the implication without changing them.

Choose the profile with the user; do not infer it from the roadmap.

## Register the started work

When the flow starts its work, the initial state file also holds the `project`
line with the repository-relative path and stage ID, so a later project session
can find the work. Keep it in every later state update.

## Complete the stage

Completing the flow also updates that stage in the project document in the
flow's checkout: its status, a concise outcome, and a link to the archived plan, keeping
earlier flow links and other stages intact. Compare the stage's current goal
with the flow's contract and outcome first; record an agreed no-change
conclusion as such, and do not mark unresolved or changed scope complete. Commit
the stage update together with the flow's outcome and completion state. If the
project document or stage cannot be resolved, keep the flow result and report the
project update as blocked.

Do not modify another worktree or merge to publish the update, change other
stages, or start the next stage. The project skill reconciles branches and
archives the project overview.
