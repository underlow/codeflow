# Gaps in older flow text found by a walk through all profiles
Type: research | Status: open

## Observed signal
A reviewer walked `feature`, `small` and `bugfix`, each with and without a task
code reviewer, using only the flow skill files (branch
`flow/task-code-review-quality`, commit 041999b). In older text, not changed by
that work, it found (paths under `skills/flow/shared/`):

- `references/execution.md`, "Plan directory", lists the moments to commit;
  it names "each developer's completed task" but not a correction after a
  review, while `references/developer.md` tells the developer to commit its
  completed work and the correction review needs the correction's commits.
- `references/developer.md` puts reasons for keeping extra tests in the
  developer's report, and `prompts/aspects/test-quality.md` asks the reviewer
  to check them; when the flow resumes in a new session between
  implementation and review, nothing keeps those reasons.
- For `feature`, the behavior part of the specification may be reviewed before
  design, but `prompts/specification.md` writes the file only after design and
  `prompts/review-specification.md` names `specification.md` as its input.

## Hypothesis
Each can make a coordinator or agent act on a missing input; none was seen
failing in a real flow.

## Missing evidence
Whether these cases occur in practice.

## Check
For each, follow the case in a real or simulated flow and see whether the
coordinator or agent lacks what it needs.
