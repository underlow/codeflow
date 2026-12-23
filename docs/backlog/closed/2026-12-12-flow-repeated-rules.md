# Older flow rules: repeats and missing inputs
Type: research | Status: done

## Observed signal
The task code reviews of the flow skill change "one brief rule for every agent"
(commits 899de77, c466b38, fe28455 on branch `flow/task-code-review-quality`)
found these places in older text, not changed by that task, where one rule is
written more than once. Paths are under `skills/flow/`.

- How to launch an agent by preset is in `claude/SKILL.md` (lines 10–12),
  `codex/SKILL.md` (10–11), and two sections of
  `shared/references/coordinator.md`, "Choosing a model" and "Codex agents".
- "A new flow starts with the problem step; choose the profile only after it"
  and what an empty argument means are in both `SKILL.md` files (6–8),
  `shared/references/phases.md` (line 4) and `shared/references/execution.md`,
  "Resolve a request"; the `SKILL.md` summaries of the empty argument differ
  from `execution.md`.
- `shared/references/coordinator.md`, "Choosing a model", lists the four roles
  in order twice in one paragraph.
- `shared/prompts/review-change.md` asks every aspect reviewer to trace each
  user action to its visible result; `shared/prompts/aspects/behavior.md` gives
  the same trace to the behavior reviewer, so test and quality reviewers do it
  too.
- `shared/references/phases.md`, "Planning" and "Implementation", restate parts
  of `coordinator.md`, "Assigning work" (the checkout, the prompt, one developer
  per task) next to inputs specific to the step. The user decided on
  2026-12-12 that inputs specific to a step stay where the step is described.

Found by the task code reviews of the change "the review process" on the same
branch (commits 549b312, c59cb0a):

- Where the separate simplification reviewer runs is stated in
  `shared/references/phases.md` (profile table, lines 17–19, and the "Detailed
  prompts" table) and in `shared/references/review.md`, "Simplification
  review"; only the last says it runs in parallel on the same revision.
- Who decides about a task that cannot be made small enough is in both
  `shared/references/phases.md`, "Planning", and `shared/references/tasks.md`.
- Asking separately for each change that needs approval is in both
  `shared/references/phases.md`, "Agreeing a document with the user", and
  `shared/references/approval.md`.
- The final commits are described in pieces in
  `shared/references/execution.md` ("Plan directory" commit points, "Finish a
  flow", "Archive a finished plan") and `shared/references/project-stage.md`;
  the commit point list reads as separate outcome and archive commits while
  "Finish a flow" combines them.

A walk through all profiles on the same branch (commit 041999b) found inputs
an agent may lack:

- `shared/references/execution.md`, "Plan directory", lists the moments to commit;
  it names "each developer's completed task" but not a correction after a
  review, while `shared/references/developer.md` tells the developer to commit its
  completed work and the correction review needs the correction's commits.
- `shared/references/developer.md` puts reasons for keeping extra tests in the
  developer's report, and `shared/prompts/aspects/test-quality.md` asks the reviewer
  to check them; when the flow resumes in a new session between
  implementation and review, nothing keeps those reasons.
- For `feature`, the behavior part of the specification may be reviewed before
  design, but `shared/prompts/specification.md` writes the file only after design and
  `shared/prompts/review-specification.md` names `specification.md` as its input.

## Hypothesis
Each repeat can drift from the other copies when one is edited, as happened
with the agent brief, where four copies came to say different things. Each
missing input can leave a coordinator or agent without what it needs; none was
seen failing in a real flow.

## Missing evidence
Whether each repeat is a real risk or a harmless reminder; none was checked
beyond the reviewers' reading.

## Check
For each missing input, follow the case in a real or simulated flow and see
whether the coordinator or agent lacks what it needs. For each repeat, decide whether the copies can disagree in a way that changes
what a coordinator or agent does; keep one statement and link to it where they
can.

## Outcome
2026-12-23: every item was compared with the current text by reading; no flow
was run.

Fixed in the commit that closes this item:
- `execution.md` allows committing a correction, and names the outcome and
  archiving as one commit.
- The developer gives the reason for an extra test in the commit message, where
  the test reviewer looks for it.
- The behavior part of `specification.md` is written before an early review.
- Tracing user actions, checking a bug fix, and looking for unapproved changes
  belong to the behavior reviewer only; each reviewer keeps to its own focus.

Left as they are, because the copies agree and do not change what an agent
does: launching by preset, the problem step before the profile and the empty
argument, the four roles, step inputs in `phases.md`, where the simplification
reviewer runs, who decides about a task that is too large, and asking
separately for each approval.
