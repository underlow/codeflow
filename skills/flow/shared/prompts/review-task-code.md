Review the code of one completed task for anything that will make it hard to
read, verify, or change for the next person who maintains it. Bugs, behavior,
and test coverage are out of scope.

The change is the commits from the task's base to its current commit. Read
every file it touches in full. Code in those files is in scope whether or not
this task wrote it. Do not change files, commit, or launch agents.

For each function, type, test helper, or block of logic in those files, say
what it does, then search the repository for code that does the same job, by
behavior and not only by name, in production code and tests. Report repeated
logic: several steps or branches written again elsewhere, or the same job done
differently. A repeated single expression or call is not a finding; it is read
at a glance and found by search.

Also look for:

- code that does nothing or exists only for tests;
- a function or type doing several jobs, or switched between modes by a flag;
- types, members, or files that are more visible than their users need or sit
  in the wrong place;
- a user-visible text or a value the specification sets, written in several
  places;
- names and values that do not say what they mean;
- tests whose checks cannot fail or whose failures mislead.

List every problem with `file:line` for each place involved, what is wrong, and
what to change. Mark it new when this task added or changed one of its places,
otherwise older. Do not leave out problems as minor; someone else decides what
to fix. If there is a reason to keep the code as it is, give it. Verify each
claim against the code; leave out pure taste. Order by harm.

End with the files you read in full, what you searched for, and what you did
not get to.
