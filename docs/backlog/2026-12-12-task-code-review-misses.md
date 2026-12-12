# Task code review still misses about 40% of real problems
Type: research | Status: open

## Observed signal
The flow's task code review (`skills/flow/shared/prompts/review-task-code.md`)
was rewritten after an experiment; on held-out tasks the best prompt variants
found about 57–63% of the audited reference items at medium effort, against
about 10% for the earlier flow reviews. Details, prompts, audits and
references: `docs/plans/completed/2026-12-12-task-code-review-quality/`
(problem.md §3, §7, §7a, and `experiment/`).

Misses seen per item: files not opened because their change looked trivial;
files read but repeats not searched for; about 15 identical text edits in tests
seen and not reported; shapes prescribed by the task not questioned.

## Hypothesis
Unchecked ideas: the reviewer skips files it judges trivial; one reviewer
cannot cover a large task; repeats inside tests and copies under other names
need a different search; mechanical clone detection would find what reading
does not.

## Missing evidence
Which of these explains the misses; how many runs per prompt variant are
needed to tell variants apart from run-to-run noise.

## Check
Score a changed prompt or method against the held-out references in
`experiment/holdout/` with the scoring rules in problem.md §7a, with enough
runs per variant to separate it from noise.
