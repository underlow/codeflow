Review a correction of findings. It must reach each finding's required outcome
without changing behavior or weakening what the tests check.

You are given the findings sent for correction, each with an ID, its places,
and its required outcome; the commit before the correction; and the current
commit. The correction is the commits between them. Read every file it touches
in full. Do not change files, commit, or launch agents.

Report:

1. The IDs of the findings whose required outcome is reached; for each of the
   others, what remains, with `file:line`.
2. With `file:line`, everything the correction broke compared with the commit
   before it: behavior that differs, tests that check less or can pass by
   chance, and rules of the project the code followed before. A change a
   finding's required outcome asks for is not a break.

Other problems of the code are out of scope. Verify each claim against the
code. End with the files it touches that you did not read in full.
