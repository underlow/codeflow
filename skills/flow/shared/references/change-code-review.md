# Code review of the whole change

The goal: what makes the change's code hard to read, verify, or change is found
and fixed before delivery, without spending the user's time on details and
without loops.

When no task code review ran on the change, a separate reviewer runs
`review-change-code` once, in the first round of the whole-change review.
Divide it by subsystem when the change is too large for one reviewer, and name
each reviewer's part. The reviewer marks each finding new, when the change
added or changed one of its places, or older.

Fix a new finding when the code becomes simpler to read or change. Bring the
user the findings that need a decision about direction.

A fixer corrects the accepted findings with `fix`. Give each finding an ID, its
places, and the required outcome. A fresh reviewer then runs
`review-correction`. The fixer repairs what it reports, without another
review; bring the user what the repair could not settle.

Do not weigh older findings. Write one item with `Type: research` in
`docs/backlog/` listing them with their places and naming the review. Record
them even though the backlog skill does not otherwise record unrequested
improvements.
