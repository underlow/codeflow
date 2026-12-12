# Plan: task code review quality

Contract: [problem.md](problem.md). More items are added from the results of
item 1.

## 1. Find out why the review misses most problems and design a solution

Done: the experiments in problem.md §3 led to the prompt in §2. Input: the
observations in problem.md §3.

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

- replace `review-task-code.md` with the prompt below;
- the task code reviewer no longer gets `reviewer.md`;
- the coordinator accepts work by meaning in the whole flow and opens code only
  when a finding contradicts what it knows and the decision depends on it;
- the coordinator returns a review that says it did not read touched files;
- the coordinator's brief holds the checkout, commits, task, and links to
  agreed documents and project rules, not its own conclusions.

The prompt (variant F plus the item on several jobs and mode flags):

````markdown
Review the code of one completed task for anything that will make it hard to
read, verify, or change for the next person who maintains it. Bugs, behavior,
and test coverage are out of scope.

The change is the commits from the task's base to its current commit. Read
every file it touches in full. Code in those files is in scope whether or not
this task wrote it. Do not change files, commit, or launch agents.

For each function, type, test helper, or block of logic in those files, say
what it does, then search the repository for code that does the same job, by
behavior and not only by name, in production code and tests. Report code that
repeats it, and code that does the same job differently from it.

Also look for:

- code that does nothing or exists only for tests;
- a function or type doing several jobs, or switched between modes by a flag;
- types, members, or files that are more visible than their users need or sit
  in the wrong place;
- one rule or fact held in several places;
- names and values that do not say what they mean;
- tests whose checks cannot fail or whose failures mislead.

List every problem with `file:line` for each place involved, what is wrong, and
what to change. Do not leave out problems as minor; someone else decides what
to fix. If there is a reason to keep the code as it is, give it. Verify each
claim against the code; leave out pure taste. Order by harm.

End with the files you read in full, what you searched for, and what you did
not get to.
````
