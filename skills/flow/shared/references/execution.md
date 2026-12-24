# Workspace, state, and resume

A plan's path determines the checkout. When it is a worktree, pass that
absolute path to every tool and agent.

## Resolve a request

List the repository's worktrees with `git worktree list --porcelain`. An
argument may name a plan directory in any worktree, a description file, a
backlog item file, or a project document with a stage ID, such as
`docs/projects/app.md S12`; ask about an argument that matches none. A backlog
item file becomes the flow's source document.

Without an argument, list unfinished plans in `docs/plans/` of every worktree
with each one's feature, profile, phase, branch, and absolute path. A plan is
recognized by its `state.txt`; `complete` and `cancelled` plans are finished.
Finished plans still in `docs/plans/` of this checkout were not archived:
archive them as described in [Archive a finished plan](#archive-a-finished-plan).
For a requested plan or stage history, look in `docs/plans/` and
`docs/plans/completed/`.

Until the user confirms `problem.md` and either chooses the profile or agrees
that no change is warranted, create no branch, plan directory, state, or
commit; keep experiments outside the repository or remove them. Then:

1. Choose a `flow/<slug>` branch in the current checkout by default, adding a
   suffix if the name is taken. If the user's uncommitted changes would overlap,
   offer a separate worktree or let them resolve it; never stash, discard, or
   commit their work. Before creating a worktree, tell the user if the analysis
   relied on uncommitted changes it will not contain.
2. For a backlog item, move it into the plan directory as `backlog-item.md` and
   commit only that move on the current branch, so other checkouts stop
   offering it.
3. Create the branch or worktree, write the document and `state.txt`, and
   commit them. Record the item's original path and the branch from step 2 in
   the `backlog` line.

When the user supplies a project document or the plan's state names a project,
also follow [project-stage.md](project-stage.md). Otherwise ignore project
documents.

## Plan directory

Each active plan lives in `docs/plans/<date>-<slug>/` and holds only the contract
documents, `plan.md` with optional `tasks/`, `state.txt`, `backlog-item.md`
when taken from the backlog, and `findings.md` when needed. Routine progress
lives in the conversation and Git history.

Besides the backlog item move, commit only at these points, always with explicit
paths: the first contract document with the initial state; the remaining
contract documents and the plan together once planning is finished; each
developer's completed task or correction; agreed contract or plan revisions
before dependent work continues; a backlog item for older review findings or for
entries left in `findings.md`, with the task or review it came from; the
outcome and final state together with archiving the plan; and archiving a plan
found finished earlier.

## State

You alone write `state.txt`, after the work it records exists: a few plain
`key: value` lines that you read whole. Record what resume needs and Git cannot
show, for example:

```text
profile: feature
phase: implementation
status: paused
task: T2
planner: claude opus medium
developer: claude opus low
reviewer: codex sol medium
code-reviewer: claude opus low
reviewed: 537f44de53
project: docs/projects/mvp.md S4
backlog: docs/backlog/2026-10-24-item.md on master
```

Use `status` only for `paused`, `blocked`, `complete`, or `cancelled`. Derive
worktree and branch from Git. The base of the change is the parent of the first
commit that added the plan directory at its original path, including for
archived plans:
`git rev-parse "$(git rev-list --reverse HEAD -- docs/plans/<plan> | head -1)^"`.
Model choices never go into the contract or plan.

`findings.md` holds unresolved findings, their evidence, and user-accepted
dispositions only when they must survive a session. Keep one current file and
remove findings once resolved; what remains at the end is closed as described
in [Finish a flow](#finish-a-flow).

## Finish a flow

To complete a flow, add a concise outcome to `plan.md` or `problem.md`: what
was delivered or why no change was warranted, links to the relevant commits,
actual verification, material limits, and any implication for dependent work.
Write `status: complete`.

To cancel a flow, record why in the same place and write `status: cancelled`.
If the flow took a backlog item, move the item back to its original path on the
recorded branch, add what the flow learned, and commit only that file there.

Before archiving, whether the flow is completed or cancelled, go through
`findings.md` if there is one. Bring the user every entry that still waits for
their decision. Then write under each entry how it ended:

- corrected, with the commit;
- rejected, with the reason;
- accepted by the user as it is, and recorded in the outcome as a limit with
  its full consequence;
- moved to `docs/backlog/`, with a link to the item, when it is still to be
  fixed or checked.

Keep the file and archive it with the plan.

Then archive the plan as below, before merge, committing the outcome, state,
closed findings, and the stage update for a project flow together with the
move.

### Archive a finished plan

Move the entire plan directory from `docs/plans/<plan>/` to
`docs/plans/completed/<plan>/` in this checkout. If the destination already
exists, report the conflict and preserve both directories. Repair relative
links in the moved documents and references to the plan in this checkout, and
verify that they resolve. Commit the move and reference updates with explicit
paths. A finished plan left in place in another worktree is reported, not
moved from here.

### Clean up after merge

Once the flow's result, including its outcome, is merged into `master`, clean
up without a separate request:

1. Confirm the merge in current Git history; a `complete` state is not
   evidence. If it is not merged, report the cleanup as pending; do not merge
   to enable it.
2. List the flow's temporary files, worktrees, and local branches, and check
   each for uncommitted or untracked work and processes using it.
3. Remove only what belongs to this flow and is preserved in `master` or
   disposable. Keep committed plan documents and anything unrelated or
   uncertain.
4. Remove worktrees from a retained checkout with Git's worktree and branch
   commands, without force.
5. Report what was removed, what remains, and why.

## Resume

Check that the worktree exists, its branch contains the plan's commits, and the
plan files are present. Read the state and findings, and determine from Git
what actually finished; the state file may be stale.

The other plan files:

- `problem.md`: the problem, desired result, and scope; for a `bugfix`, also the
  cause and what to correct.
- `specification.md`: requirements, acceptance examples, and design of a
  `feature`.
- `plan.md` and `tasks/`: tasks, their order, and checks of the whole feature;
  for `small`, also the requirements and technical approach.

Rerun any check whose result is not retained. If an agent may still be running,
account for it first. Ask only what cannot be inferred.

Use the recorded model choices, or choose as described in
[coordinator.md](coordinator.md#choosing-a-model) if they are absent or
unavailable on this platform. If code changed after a clean review, reassess
the affected scope before delivery.
