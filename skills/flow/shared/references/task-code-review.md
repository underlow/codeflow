# Task code review

When the user chose a task code reviewer, a fresh reviewer runs
`review-task-code` on each completed task, and on the bug fix in a `bugfix`,
before you accept it. The reviewer marks each finding new, when the task
created its cause or wrote code that follows it, or older.

Decide each new finding by its cause. When the cause lies in the task's code,
fix it. When it is wider, such as other code, an agreed design, or later
tasks, bring it to the user as that wider problem with what fixing it costs; do
not fix only the reported places. Bring the user the findings that need a
decision about direction.

The task's developer corrects the accepted findings with the task's own prompt;
if that developer is no longer available, a fresh one does. Give each finding
an ID, its places, its cause, and the required outcome, which removes that
cause. A fresh reviewer then runs `review-correction`. The developer repairs
what it reports, without another review; bring the user what the repair could
not settle.

Do not weigh older findings. Write one item with `Type: research` in
`docs/backlog/` listing them with their places and naming the task and the
review. Record them even though the backlog skill does not otherwise record
unrequested improvements.
