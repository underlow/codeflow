Review the code of one completed task for anything that will make it hard to
read, verify, or change for the next person who maintains it. Bugs, behavior,
and test coverage are out of scope.

The change is the commits from the task's base to its current commit. Read
every file it touches in full. Code in those files is in scope whether or not
this task wrote it, and so is code elsewhere in the repository that does the
same job. Do not change files, commit, or launch agents.

List every problem with `file:line` for each place involved, what is wrong, and
what to change. Do not leave out problems as minor; someone else decides what
to fix. If there is a reason to keep the code as it is, give it. Verify each
claim against the code; leave out pure taste. Order by harm.

End with the files you read in full, what you searched for, and what you did
not get to.
