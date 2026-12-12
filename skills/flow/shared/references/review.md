# Independent review

Inspect the diff before proposing the review plan to the user. For `feature`,
assign independent reviewers for behavior and integration
(`aspects/behavior`) and for code quality (`aspects/code-quality`). For
`small` and `bugfix`, one reviewer may cover both when the scope is manageable. When no task code
reviewer ran, also give the code-quality reviewer `review-task-code`. Tell the
reviewer that this prompt then covers the whole change, not one task, and that
its report format, including the closing list of files read, replaces the one
in reviewer.md.

Assign `aspects/test-quality` to the behavior reviewer for a few focused checks.
Use a separate test reviewer when assessing coverage is substantial, for example
with complex fixtures, extensive expectation changes, or claims that existing
tests protect several new paths. If code quality review spans more than one reviewer can
inspect in context, divide it by subsystem and give each reviewer the full
code-quality checklist and the relevant callers across its boundaries.

Add specialists for concrete risks such as security and permissions, irreversible
data changes, concurrency, or performance at the expected scale. Explain which
risks need separate review and which the main reviewers can cover.

Wait for agreement on the plan before launching reviewers.

## Assignment

Give each reviewer except the task code reviewer [reviewer.md](reviewer.md),
its detailed prompt from [phases.md](phases.md#detailed-prompts), any selected
aspect file, and:

- for code: the checkout, base and current commits, unrelated user changes to
  exclude, the contract, the focus, earlier findings with their corrections,
  accepted risks, existing validation evidence, and whether running checks in
  this checkout is safe;
- for a document: the document, its upstream contract, and earlier findings.

Do not send the planning conversation.

## Task code review

When the user chose a task code reviewer, a fresh reviewer runs
`review-task-code` on each completed task before you accept it. It does not
get reviewer.md. Give it only the checkout, the task's base and current
commits, the task, and links to the agreed documents and project rules. Do not
add your own conclusions, places to check, suspected problems, or lists of what
not to report; the reviewer decides where to look.

The report ends with the files the reviewer read in full and what it did not
get to. If it did not read every file the task touched in full, send the review
back or run a fresh reviewer before you weigh it.

The reviewer reports everything; you decide what to fix. Weigh each finding by
its meaning, as described in
[coordinator.md](coordinator.md#accepting-work-and-findings); open the code
only when a finding contradicts what you know and your decision depends on it.
Fix it when the code becomes simpler to read or change. Copies that would
diverge, or that could only be merged with a mode flag or across different
owners, are often better left alone. A general rule alone is no reason to fix
or to keep a finding, including a file size limit or code that existed before
the task. Bring the findings that need a judgment about direction to the user.

Send accepted findings to the same developer when it is still available,
otherwise to a fresh one with the task and the findings. The developer changes
only the accepted findings and may reject one with evidence. A fresh reviewer
then runs `review-task-code` on the correction's commits: the files it touched in
full, and whether anything became worse than before. It is not a check against
the list of requested changes. If a second round still leaves problems, ask the
user.

## Simplification review

In every whole-change review, and for `feature` on the specification before
planning, a separate reviewer runs `review-simplification` in parallel with the
other reviewers of the same revision. Give it the original goal, the contract,
and the complete change or specification, but not the other reports.

## Findings

The same rules apply to findings on documents and on code.

1. First look for a reason the finding is wrong. Name the requirement or agreed
   decision it rests on and what happens if it stays unresolved. If nothing
   supports it, dismiss it or name the missing fact. If it rests on a new
   guarantee, name that guarantee; the user decides whether to add it.
2. Merge duplicates. When there are several findings, check whether one mistake
   in the requirements, plan, or implementation explains them, and whether
   local fixes would leave that cause in place; if so, compare fixing them one
   by one with revising the underlying decision. For a plan, ask whether you
   would still propose the revised plan for the original goal. When the
   simplification review proposes removing a mechanism or requirement, settle
   that with the user before assigning fixes in the code it would remove.
3. Judge the reviewer's proposed remedy separately from the problem: could a
   simpler change reach the required outcome within the agreed design? A remedy
   that changes the design or requirements needs that decision first.
4. Bring the user findings whose correction or acceptance needs a product or
   risk decision. When the user accepts a consequence a reviewer rated high,
   show the exact scenario and both assessments, and record the decision. Do
   not reopen an accepted risk without new evidence. A requirement conflict
   needs correction or explicit acceptance whatever its label.
5. Describe each assigned correction as the confirmed problem and the required
   outcome, in your own words; you may attach the original finding. Prescribe
   a specific remedy only if you can explain why it is required.

After a fix, a fresh reviewer checks the corrections and affected behavior
using `review-change` with `aspects/behavior` and, when tests changed,
`aspects/test-quality`. Consider another simplification review only if the
corrections materially changed the design.
Broaden review when a fix changes shared behavior. When another broad round has
uncertain value or the same findings keep returning, ask the user instead of
looping.
