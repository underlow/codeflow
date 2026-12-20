# Code review of the whole change

When no task code review ran on the change, a separate reviewer runs
`review-change-code` once, in the first round of the whole-change review.
Divide it by subsystem when the change is too large for one reviewer, and name
each reviewer's part. The reviewer marks each finding new, when the change
created its cause or wrote code that follows it, or older.

Decide each new finding by its cause. When the cause lies in the change's code,
fix it. When it is wider, such as other code, an agreed design, or later
tasks, bring it to the user as that wider problem with what fixing it costs; do
not fix only the reported places. Bring the user the findings that need a
decision about direction.

A fixer corrects the accepted findings with `fix`. Give each finding an ID, its
places, its cause, and the required outcome, which removes that cause. A fresh
reviewer then runs `review-correction`. The fixer repairs what it reports,
without another review; bring the user what the repair could not settle.

Do not weigh older findings. Write one item with `Type: research` in
`docs/backlog/` listing them with their places and naming the review. Record
them even though the backlog skill does not otherwise record unrequested
improvements.
