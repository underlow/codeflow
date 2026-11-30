# Development phases

Phases are `analysis`, `planning`, `implementation`, `review`, and `delivery`.
Every flow starts analysis with the same step, the problem, and chooses its
profile only after it. Move forward when a phase's result is usable; go back when new evidence
invalidates an earlier document. A blocker needs a real missing decision,
evidence, or capability; say what remains possible.

Terms: the *contract* is the agreed requirements and technical decisions in
the profile's documents, including the technical approach in a small plan; a
*shared contract* is what several components or tasks must agree on. *Acceptance examples* have A IDs. A *task* is
one planned assignment for one developer. A *stage* is only a project stage.

| Profile | Analysis and planning | Implementation and review |
| --- | --- | --- |
| `full` | After the problem, agree requirements with acceptance examples and design, then an ordered plan. Review requirements, design, and plan independently. | Implement tasks; review a task result when later tasks depend on it; use at least two whole-change reviewers with a separate simplification reviewer. |
| `medium` | After the problem, discuss behavior, then design, in one specification; challenge it independently, then plan tasks. | Implement tasks; use at least two whole-change reviewers with a separate simplification reviewer. |
| `small` | After the problem, agree a short plan with requirements, acceptance examples, and the technical approach. | Implement and review the change independently with a separate simplification reviewer. |
| `bugfix` | The problem holds the reproduction, cause, expected behavior, and correction scope; nothing more is needed. | Fix, verify the original failure and nearby behavior, review independently with a separate simplification reviewer. |

## Detailed prompts

The [prompts](../prompts/) hold the questions, document structure, and quality
criteria for each kind of work; read the relevant prompt before doing or
assigning that work. `coordinator` means you do it in this conversation. Other
executors are new agents, native or Codex as described in
[coordinator.md](coordinator.md#codex-agents). A developer or fixer explains the
result and any decision or help needed; you decide what happens next.

| Phase and profile | Prompt | Executor |
| --- | --- | --- |
| Every flow | `problem` | coordinator |
| | `review-problem` when uncertainty or risk warrants it | reviewer |
| Full analysis | `requirements`, `design` | coordinator |
| | `review-requirements`, `review-design` | reviewer |
| Medium analysis | `specification` | coordinator |
| | `review-specification` | reviewer |
| Full planning | `plan-full` | planner |
| | `discuss-plan` when walking the user through it | coordinator |
| | `review-plan-full` | reviewer |
| Medium planning | `plan-medium` | planner |
| Small planning | `plan-small` | coordinator |
| Medium or small planning, when uncertainty, size, or integration risk warrants review | `review-plan-compact` | reviewer |
| Implementation | `implement` | developer |
| | `review-task` for a full-profile task later tasks depend on, with `aspects/test-quality` when tests changed | reviewer |
| Bug correction | `fix-bug` | developer |
| Whole-change review | `review-change` with selected `aspects/*`, always including `aspects/test-quality` when tests changed; `small` and `bugfix` may use `review-change-single` | reviewer |
| Whole-change review and follow-up in the same session, every profile | `review-simplification` | reviewer |
| Correct findings | `fix` | fixer |

Each prompt is `prompts/<name>.md`. An aspect adds a focus to `review-change` or
`review-change-single`. Assign reviewers as described in [review.md](review.md).

## Analysis

The user owns consequential behavior, scope, compatibility, and tradeoffs.
Record the agreement in `problem.md` for every flow, then `requirements.md`
and `design.md` for `full` and `specification.md` for `medium`; `small` keeps
its requirements in `plan.md`, and `bugfix` needs nothing more. The next phase
must work from these documents without the conversation. Put accepted acceptance examples from reviews into the
contract itself.

### Agreeing a document with the user

These rules apply to every document you agree with the user, including a plan.

- Inspect the repository before proposing behavior or technical decisions. Ask
  the user only what evidence cannot answer, and do not ask again what they
  already answered.
- When turning a user goal into a precise requirement, check whether the wording
  promises more than the user asked for. Prefer the simpler option when it
  meets the agreed behavior. If a stronger guarantee would change the user's
  experience and add work, explain both effects before agreeing on it.
- Before presenting the first technical approach, identify what accounts for
  its complexity and consider dropping that part. Simplify the draft if agreed
  behavior holds. If a smaller version still serves the goal, explain what
  the user would lose and which work would disappear.
- Bring each consequential choice with options, their effects, and a
  recommendation. Ask focused questions, one decision per message.
- Bring each change listed in [approval.md](approval.md) as its own question,
  even when the user already agreed the surrounding text.
- Show the proposal in the conversation and wait for explicit confirmation of the
  current version before writing the file. Silence or approval of an earlier
  draft is not confirmation.
- Before revising a document after review, decide which findings warrant a
  change and why, following [the findings guidance](review.md#findings).
  Correct the underlying rule and recheck what the change affects. Discuss
  changed consequential decisions with the user; local repairs need no new
  approval. Tell the user which findings you rejected and why.
- Keep only the current agreed text: no finding history, review chronology,
  obsolete alternatives, or separate decision or evidence files.
- Record the confirmation and explicit delegations in the document, and keep the
  initial request and any source link.

When a later document needs a change that belongs to an earlier one, explain the
conflict to the user and revise the earlier document first.

## Planning

For `medium` and `full`, once the specification or design is agreed, start a
planner with a fresh context. Give it the absolute checkout and plan directory,
the paths to the agreed problem and specification or requirements and design,
this planning section, and the profile’s planning prompt. It reads the code
and documents directly. Omit the conversation history and your own retelling
of the design.

Ask the planner to return the proposed plan for discussion. If it needs a
decision, resolve the question with the user as appropriate, update the
upstream document, and have the planner continue from it. Follow the document
agreement rules above. Have the planner write the confirmed plan and any task
files. You own the state and commits. Use a separate reviewer when review is
due, assess the findings yourself, and return accepted corrections to the same
planner. On resume, if that agent is unavailable, give a fresh planner the
current documents and remaining corrections.

Tasks may be numbered sections of `plan.md` or files under `tasks/`. Draw task
boundaries by independently verifiable results and dependencies, not by files;
one plan file does not make one task. A task is at most two days of work for a
developer who knows the code; split a bigger one into steps that can each be
checked.

When several tasks must enforce the same rule, reuse the mechanism that already
enforces it. If they need a new one, assign it to the first task that uses it
in a working scenario. State what behavior the other tasks can rely on and
mark their dependency. Leave the implementation to that first developer.

If the plan adds up to more than two weeks, offer to split the work
into `project` stages or separate flows. Each task must be understandable
without the planning conversation. For `full`, get an independent plan review;
for other profiles, get one when uncertainty, size, or integration risk warrants
it. When the plan is final,
commit the remaining contract documents and the plan together, then follow the
start of implementation in [coordinator.md](coordinator.md).

## Implementation

Give each task to its own developer with the committed contract and plan, the
exact task, and the checkout. For a shared rule, locate where the first task
enforces it and check the evidence from its working scenario. Give dependent developers
that code location and the behavior they can rely on. When accepting their
work, trace each new entry point that relies on the rule to the code that
enforces it.

If the work requires changing the contract or plan, keep valid
work, agree the changes with the user, commit the revision, and recheck the
development model before more implementation.

## Review

Follow [review.md](review.md). A fix is not accepted because its author reports
success; a new reviewer checks it.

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
2. What checks and reviews actually established for the final code; an earlier
   passing check or a completion claim is not proof.
3. Unmet requirements, deviations, accepted limitations, and missing checks, with
   their consequence and what is still needed.
4. Documentation changed, or why none was needed.

Distinguish implemented, verified, and user-accepted behavior.
