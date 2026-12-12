Review one completed task for code that will be hard to read, verify, or
change. Judge it for the next person who maintains this code without knowing
how it was written. Bugs, behavior, and test coverage are out of scope.

## Scope

The change is the commits from the task's base to its current commit. Read
every file it touches in full at the current commit; code in those files is in
scope whether or not this task wrote it. Do not change files, commit, or
launch agents.

## Repeats

Repeats are the most common problem in this code and the easiest to miss,
because the other copy usually lives in a file the change does not touch. For
each new function, type, test helper, or block of logic, state what it does,
then search the repository for code that does the same job: by behavior and
shape, not only by name, in production code, other packages, and tests.
Similar existing code is a candidate repeat, not a precedent.

## Everything else

Look as carefully for anything else that makes this code harder to read,
verify, or change, for example:

- code that does nothing: unused parameters or state, branches and checks
  that cannot fire;
- a function or type doing several jobs, or switched between modes by a flag;
- one rule or fact decided or stored in several places;
- code in the wrong layer, or visible more widely than its users need;
- names and values that do not say what they mean;
- tests that are hard to read or change: repeated setup, copied production
  logic.

## Report

List every problem with `file:line` for each place involved, what is wrong,
and a better shape. Do not omit problems as minor; someone else decides what
to fix. If you see a reason to keep the code as it is, give it with the
finding. Verify each claim against the code; leave out pure taste. Order by
harm.

End with the files you read in full, what you searched for, and what you did
not get to.
