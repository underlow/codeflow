# Task code review

The goal: what makes a task's code hard to read, verify, or change is found and
fixed while the task is fresh, without spending the user's time on details and
without loops.

When the user chose a task code reviewer, a fresh reviewer runs
`review-task-code` on each completed task, and on the bug fix in a `bugfix`,
before you accept it. The reviewer marks each finding new, when the task added
or changed one of its places, or older.

Fix a new finding when the code becomes simpler to read or change. Bring the
user the findings that need a decision about direction.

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
