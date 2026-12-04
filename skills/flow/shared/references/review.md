# Independent review

Inspect the diff before proposing the review plan to the user. For `feature`,
assign independent reviewers for behavior and integration
(`aspects/behavior`) and for code quality (`aspects/code-quality`). For
`small` and `bugfix`, one reviewer may cover both when the scope is manageable.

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

Give each reviewer [reviewer.md](reviewer.md), its detailed prompt from
[phases.md](phases.md#detailed-prompts), any selected aspect file, and:

- for code: the checkout, base and current commits, unrelated user changes to
  exclude, the contract, the focus, earlier findings with their corrections,
  accepted risks, existing validation evidence, and whether running checks in
  this checkout is safe;
- for a document: the document, its upstream contract, and earlier findings.

Do not send the planning conversation.

## Whole-change review order

Use the same revision for both passes in every profile:

1. Give a separate reviewer `review-simplification`, the original goal, the
   contract and the complete change. Keep the current round's other reports
   and suggested fixes out of this assignment. The reviews may run in parallel.
2. Once all independent reports are in, send the other findings and evidence
   to the same simplification reviewer as a follow-up. Keep their session
   available until they reply. Ask for a brief recommendation: which problems
   warrant local fixes, which call for reconsidering the approach, and which
   proposed fixes depend on unverified assumptions about what users see or
   could lose? Ask what evidence would settle any consequential uncertainty.

Check the recommendation against the evidence and decide which corrections to
assign.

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
   would still propose the revised plan for the original goal.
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
