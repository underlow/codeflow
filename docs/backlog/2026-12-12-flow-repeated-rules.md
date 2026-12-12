# Flow rules stated in several places
Type: research | Status: open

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

## Hypothesis
Each repeat can drift from the other copies when one is edited, as happened
with the agent brief, where four copies came to say different things.

## Missing evidence
Whether each repeat is a real risk or a harmless reminder; none was checked
beyond the reviewers' reading.

## Check
For each place, decide whether the copies can disagree in a way that changes
what a coordinator or agent does; keep one statement and link to it where they
can.
