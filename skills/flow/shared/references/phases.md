# Development phases

Phases are `analysis`, `planning`, `implementation`, `review`, and `delivery`.
Every flow starts with the problem step and chooses its profile only after it.
Move forward when a phase's result is usable; go back when new evidence
invalidates an earlier document. A blocker needs a real missing decision,
evidence, or capability; say what remains possible.

Terms: the *contract* is the agreed requirements and technical decisions in
the profile's documents, including the technical approach in a small plan; a
*shared contract* is what several components or tasks must agree on.
*Acceptance examples* have A IDs. A *task* is described in [tasks.md](tasks.md).
A *stage* is only a project stage.

| Profile | Analysis and planning | Implementation and review |
| --- | --- | --- |
| `feature` | After the problem, agree behavior, then design, in one specification; review it independently, with a separate simplification reviewer, then a fresh planner plans tasks. | Implement tasks; after the last task, use at least two whole-change reviewers with a separate simplification reviewer. |
| `small` | One task, no new boundary between components, and no change listed in [approval.md](approval.md). After the problem, agree a short plan with requirements, acceptance examples, the technical approach, and the task. Anything larger is a `feature`. | Implement and review the change independently with a separate simplification reviewer. |
| `bugfix` | The problem holds the reproduction, cause, expected behavior, and correction scope; nothing more is needed. | Fix, verify the original failure and nearby behavior, review independently with a separate simplification reviewer. |

## Detailed prompts

The [prompts](../prompts/) hold the questions, document structure, and quality
criteria for each kind of work; read the relevant prompt before doing or
assigning that work. `coordinator` means you do it in this conversation. Other
executors are new agents, native or Codex as described in
[coordinator.md](coordinator.md#codex-agents).

| Phase and profile | Prompt | Executor |
| --- | --- | --- |
| Every flow | `problem` | coordinator |
| | `review-problem` when uncertainty or risk warrants it | reviewer |
| Feature analysis | `specification` | coordinator |
| | `review-specification`: its behavior part before design when uncertainty or risk warrants it, the whole document always | reviewer |
| | `review-simplification` on the specification, by a separate reviewer | reviewer |
| Feature planning | `plan` | planner |
| | `discuss-plan` when walking the user through the planner's plan | coordinator |
| Small planning | `plan` | coordinator |
| Planning | `review-plan` when uncertainty, size, or integration risk warrants it | reviewer |
| Implementation | `implement` | developer |
| | `review-task-code` after each task, and after the bug fix in a `bugfix`, when the user chose a task code reviewer | reviewer |
| | `review-correction` after a correction of task code review or whole-change code review findings | reviewer |
| Bug correction | `fix-bug` | developer |
| Whole-change review | `review-change` with selected `aspects/*`, always including `aspects/test-quality` when tests changed | reviewer |
| Whole-change review, every profile, by a separate reviewer | `review-simplification` | reviewer |
| Whole-change review | `review-change-code` when no task code review ran on the change | reviewer |
| Correct whole-change review findings | `fix` | fixer |

Each prompt is `prompts/<name>.md`. An aspect adds a focus to `review-change`. Assign reviewers as described in [review.md](review.md).

## Analysis

Record the agreement in `problem.md` for every flow, then `specification.md`
for `feature`; `small` keeps its requirements in `plan.md`, and `bugfix` needs
nothing more. The next phase works from these documents without the
conversation. Put acceptance examples accepted from reviews into the contract
itself.

### Agreeing a document with the user

These rules apply to every document you agree with the user, including a plan.

- Inspect the repository before proposing behavior or technical decisions. Ask
  the user only what evidence cannot answer, and do not ask again what they
  already answered.
- Look for a simpler version before presenting a draft: wording that promises
  more than the user asked for, or a part of the approach that accounts for
  most of its complexity. If a simpler version still serves the goal, offer it
  and explain what the user would lose and which work would disappear.
- Bring each change listed in [approval.md](approval.md) as its own question,
  even when the user already agreed the surrounding text.
- Show the proposal in the conversation and wait for explicit confirmation of the
  current version before writing the file. Silence or approval of an earlier
  draft is not confirmation.
- Before revising a document after review, decide which findings warrant a
  change and why, following [the findings guidance](review.md#findings).
  Correct the underlying rule and recheck what the change affects. Changed
  decisions go back to the user; local repairs need no new approval. Tell the
  user which findings you rejected and why.
- Keep only the current agreed text: no finding history, review chronology,
  obsolete alternatives, or separate decision or evidence files.
- Record the confirmation and explicit delegations in the document, and keep the
  initial request and any source link.

When a later document needs a change that belongs to an earlier one, explain the
conflict to the user and revise the earlier document first.

## Planning

For `feature`, once the specification is agreed and reviewed, start a planner
with a fresh context. Give it the absolute checkout and plan directory, the
paths to the agreed problem and specification, and the `plan` prompt. It reads
the code and documents directly. Omit the conversation history and your own retelling
of the design.

Ask the planner to return the proposed plan for discussion. If it needs a
decision, resolve the question with the user as appropriate, update the
upstream document, and have the planner continue from it. Follow the document
agreement rules above. Have the planner write the confirmed plan and any task
files. You own the state and commits. Use a separate reviewer when review is
due, assess the findings yourself, and return accepted corrections to the same
planner. On resume, if that agent is unavailable, give a fresh planner the
current documents and remaining corrections.

Tasks follow [tasks.md](tasks.md). When the planner returns a question about
a task that cannot be made small enough, ask the user whether to split it
differently or keep it.

If the plan has more than about eight tasks, offer to split the work into
`project` stages or separate flows. Get plan reviews as listed in the table
above. When the plan is final, commit the remaining contract documents and the
plan together, then continue as described in
[coordinator.md](coordinator.md#after-planning).

## Implementation

Give each task to its own developer with the committed contract and plan, the
exact task, and the checkout. When the user chose a task code reviewer, run
it on each completed task before accepting the task, as described in
[task-code-review.md](task-code-review.md). If the work requires changing the contract or
plan, keep valid work, agree the changes with the user, and commit the revision
before more implementation.

## Review

Follow [review.md](review.md).

## Delivery

Confirm delivered behavior against the contract and actual validation, and check
that documentation was updated where behavior or usage changed. Do not claim
delivery while a crucial requirement is unresolved. Record the outcome and
complete the flow as described in [execution.md](execution.md).
If the result is already merged into `master`, finish with
[cleanup](execution.md#clean-up-after-merge) of temporary files, worktrees, and
local branches that are no longer needed. Otherwise report cleanup as pending.

Report to the user in plain language:

1. What users can now do.
2. What checks and reviews established for the final code, keeping apart what
   is implemented, what is verified, and what the user accepted; an earlier
   passing check or a completion claim is not proof.
3. Unmet requirements, deviations, accepted limitations, and missing checks, with
   their consequence and what is still needed.
4. Documentation changed, or why none was needed.
