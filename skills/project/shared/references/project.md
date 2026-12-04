# Project goal and stage plan

`project` helps the user organize intended work into a goal and stages, keep
that plan current, and choose the next stage. It does not investigate: do not
reproduce bugs, read application code, research feasibility or causes, choose
technical solutions, or delegate such work. All of that happens inside each
stage's ordinary `flow`. Before splitting work, briefly assess the intended
user benefit from the available context and keep proposed solutions tentative.
When an important unknown could change the direction, put a stage that settles
it before the work that depends on it. Do not choose flow profiles or write
implementation plans here.

Ask about a consequential decision in an ordinary message, one decision per
message. Use the question tool only for choices that need no explanation, such
as continue/stop. Describe each option by what changes for the user and what it
costs; say in ordinary words what an internal term or stage ID means.

## Find or create the project

A path argument selects `docs/projects/<file>.md` or an archived project under
`docs/projects/completed/`; an optional stage ID selects a stage. Without an
argument, list active project documents in the current checkout and in the
worktrees from `git worktree list --porcelain`, and let the user choose if
several match. Look in `completed/` only when the user asks for a finished
project or no active one matches. Use the selected checkout for all later work.

For a new project, help express the goal and split the work into separately
selectable stages. A stage is a meaningful piece of work, not a minimum size or
a technical task; do not invent stages or dependencies. Five reported bugs are
five stages, unchecked; each flow confirms and fixes its report or concludes
that no change is warranted. For a large application, put a stage that agrees
the API before stages that implement or consume it, without deciding the API
here; frontend work that does not need it may come earlier. The user owns the
goal, boundaries, and ordering.

Create `docs/projects/<YYYY-MM-DD>-<slug>.md`, dated by creation. It contains:

- the goal;
- shared context and constraints needed to understand the plan;
- stages with stable IDs: the reported problem or requested work, its goal,
  material boundaries and dependencies, status, a concise outcome when known,
  and links to its flow plans.

Acceptance criteria, reproduction, requirements, design, and tasks belong to
flow; do not duplicate them or create handoff files or a decision log. Near the
top, include this warning for the future flow reader:

> This is a high-level plan based on the user's request. Reported bugs,
> assumptions about causes, technical necessity, and dependencies have not been
> verified; stage order is provisional. Agreement on this document approves the
> intended direction, not its technical claims. Each stage's flow independently
> checks its premises, refines its scope, and determines whether to implement,
> fix, propose no change, or recommend revising the project plan.

When context from the conversation supports a claim, name its source and
limits. Once the user agrees on the plan, commit the document in a focused
commit and offer to start a stage.

## Stage status

| Status | Meaning | Set by |
| --- | --- | --- |
| `open` | Not finished. Running flows are shown on return, not recorded. | project, at creation |
| `complete` | A finished flow's outcome covers the current goal: delivered, defect not confirmed, or no change warranted. The outcome says which. | flow at completion; project for a forgotten one |
| `superseded` | Replaced by other stages after a plan change. | project, with the user |
| `reopened` | Was complete; the user reopened the same goal. The earlier outcome and link stay; the new flow is linked separately. | project, with the user |

A cancelled or abandoned flow leaves its stage `open`. A materially different
goal is a new stage ID; the old stage keeps its outcome and links.

## Return to a project

The document in each checkout records only what that checkout contains. Flows
on other branches reach it when they are merged.

1. Find this project's flows: plans under `docs/plans/` and
   `docs/plans/completed/` whose `state.txt` has this project and a stage ID, in
   this checkout, in every other worktree, and on local `flow/*` branches
   without a worktree (read them with `git show <branch>:<path>`). Match the
   project's active and archived paths.
2. Show the user flows outside this checkout by stage: running, paused,
   blocked, or complete but not merged. Do not record them here. A completed
   flow on another branch is not an available dependency for later stages.
3. In this checkout, archive finished (complete or cancelled) plans still at
   `docs/plans/<plan>/` with the installed `flow` skill's "Archive a finished
   plan" procedure
   (`references/execution.md`). Mark a stage `complete` when its flow completed
   here but the stage was not updated, after checking that the flow's contract
   covers the stage's current goal; an old completion does not cover a changed
   goal. Use plan state, recorded outcomes, and Git history; do not audit code
   or rerun checks.
4. If one stage has several unfinished or conflicting flows, show them and ask
   which one continues.
5. When an outcome undermines a later stage's premise, for example a stage that
   concluded an API is unnecessary, flag the dependent stages for
   reconsideration.
6. Commit actual changes in a focused commit, without unrelated user edits.
   Make no empty commit.

Then offer to resume an unfinished flow here, or to start the next eligible
stage; if several are independent, let the user choose. Explain missing
dependencies. Do not start or chain work automatically.

## Start or resume a stage

Use the project document and stage ID as flow input: `/flow <path> S1` in
Claude Code or `$flow <path> S1` in Codex. If the stage has an unfinished flow,
resume it instead. If it is complete, show the outcome and ask whether the user
only wants to view it or to reopen the work. For a new session, give the exact
checkout and command. To continue here, load the installed `flow` skill and
follow it in this conversation as an ordinary flow, not as a subagent.

## Change the plan

When a flow result invalidates a premise or the user changes direction, explain
which stages and dependencies are affected and propose changes without
investigating them. After the user decides, edit and commit the document. Keep
IDs of unchanged stages and mark replaced stages `superseded`. Use Git for
earlier versions. A plan change never alters an active flow's agreed contract;
bring the changed goal to that flow for replanning.

## Archive or reopen a project

When every stage in this checkout is `complete` or `superseded`, mark the
project complete and move it to `docs/projects/completed/` without a separate
permission step. Repair relative links in the document and references to it in
this checkout, including `project` lines in flow state files. Never overwrite an
existing destination. Commit the move and reference updates together and
report the new path. Viewing an archived project leaves it archived.

When the user reopens a stage or adds work to an archived project, move it back
to its original location by the same rules and commit before starting flow.
