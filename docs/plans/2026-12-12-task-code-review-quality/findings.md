# Unresolved findings

Commit `ba11aba` implements plan.md §2 as written. Two task code reviews (Codex
astra medium) of the first and second implementation, and the coordinator's
walk through the flow, showed that §2 breaks the process after the first
review. Plan.md §2 must be revised before more implementation.

Cause: §2 changed the prompt and the brief rules but did not follow the
process past the first review: the review of a correction, rejected findings,
and the whole-change review. The plan had no review.

## 1. The review of a correction repeats rejected findings

The correction touches the same files. The prompt makes the reviewer read them
in full and report everything, including older code, so a fresh reviewer
reports again what the coordinator rejected. The brief may not carry the
rejected findings (that is a "do not report" list). The sentence in review.md
"Task code review" about checking whether anything became worse is addressed to
the coordinator and never reaches the reviewer. Nothing stops the loop except
"if a second round still leaves problems, ask the user".

Evidence: the second review of `e971429..ba11aba` repeated most of the first
review of `113c4af..2eafcbf`; nearly all its items were older text in the
touched files.

## 2. Older problems in touched files go to the coordinator and the user

"Code that existed before the task" is no reason to keep a finding, so every
older problem must be weighed on its merits, and direction questions go to the
user. In this flow, none of five findings in the second review concerned the
change itself.

## 3. Whole-change review when no task code reviewer was chosen

review.md lines 6–7 add `review-task-code` to the code-quality reviewer. It
then gets opposite rules: `review-change` and `aspects/code-quality` exclude
unrelated older problems and duplicated rules and ask for the most
consequential findings; `review-task-code` asks for everything in touched
files. The prompt is written for one task.

A separate reviewer with this prompt on the whole change is unlikely to cover
it: the prompt was measured on one task (about 60%), problem.md §7 records that
one reviewer may not cover a large task, and there is no split by subsystem.

User's direction, 2026-12-12: write a separate prompt for the whole change
explicitly; do not reword the task prompt to fit both.

## 4. Two rules after a correction

review.md "Task code review" prescribes a fresh `review-task-code` on the
correction; the last paragraph of "Findings" prescribes `review-change` with
`aspects/behavior` after any fix. Which applies to a task correction is not
stated. "If a second round still leaves problems, ask the user" and
coordinator.md "if the second attempt also fails, stop" count different
things.

## 5. Acceptance condition names only findings

coordinator.md "Accepting work and findings": "Open the code yourself only
when a finding contradicts what you know". A developer's work is accepted by
its report, so the condition must also cover a report.
