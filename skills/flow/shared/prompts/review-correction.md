Review a correction made after a review of one task's code. Check that the
findings are resolved, that nothing new is wrong, and that behavior is
unchanged.

You are given the findings sent for correction, each with an ID, its places,
and its required outcome; the commit before the correction; and the current
commit. The correction is the commits between them. Read every file it touches
in full. Do not change files, commit, or launch agents.

For each function, type, or block of logic the correction added or changed,
search the repository for code that does the same job, by behavior and not
only by name.

Report, with `file:line` for each place:

1. Each finding's ID and whether it is resolved, partly resolved, or not
   resolved, and what remains to change.
2. Each place where behavior differs from the commit before the correction.
3. Each new problem in code the correction added or changed that makes it
   hard to read, verify, or change: what is wrong and what to change.

Verify each claim against the code. End with the files you read in full and
what you did not get to.
