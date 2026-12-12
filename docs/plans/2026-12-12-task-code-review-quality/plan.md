# Plan: task code review quality

Contract: [problem.md](problem.md). More items are added from the results of
item 1.

## 1. Find out why the review misses most problems and design a solution

Not solved; the approach is unknown. Input: the observations in problem.md §3.

Seen in the 12 experiment runs, per missed item:

- the file was not opened: reviewers pick files from `git diff --stat` and skip
  those whose change looks like access levels only (T04 `PlaylistCommands`,
  `LyricsOperations`);
- the file was read but the repeat was not searched for: searches cover only
  what already looked suspicious, never every new piece of code (T05 third copy
  of the built-in schema block);
- seen and not reported: about 15 identical text edits in tests that three runs
  read in full (T05);
- the task prescribed the shape and the reviewer did not question it (T04
  `public struct PlaylistCommands` was in a diff one run read).

## 2. Accepted changes

From problem.md §5:

- replace `review-task-code.md` with variant D, below;
- the task code reviewer no longer gets `reviewer.md`;
- the coordinator accepts work by meaning in the whole flow and opens code only
  when a finding contradicts what it knows and the decision depends on it;
- the coordinator returns a review that says it did not read touched files;
- the coordinator's brief holds the checkout, commits, task, and links to
  agreed documents and project rules, not its own conclusions.

Variant D:

````markdown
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
````
