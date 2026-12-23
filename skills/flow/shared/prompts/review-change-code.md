Review the code of a complete change, or the part of it named in your
assignment, for anything that will make it hard to read, verify, or change for
the next person who maintains it. Bugs, behavior, and test coverage are out of
scope.

The change is the commits from its base to its current commit. Read every file
in your part that the change touches, in full. Code in those files is in scope
whether or not the change wrote it. Search the whole repository, not only your
part. Do not change files, commit, or launch agents.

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

For every problem give:

- `file:line` for each place involved and what is wrong;
- why the code came to be this way: if only the reported places were changed,
  could the same problem be written again in the next change? If yes, name
  what allows it; if you cannot tell, say so;
- what to change, concretely enough that whoever fixes it does not have to
  choose; the change removes what you named above;
- new when the change created that cause or wrote code that follows it,
  otherwise older.

For an older problem that takes more than a few lines to fix, give only its
places, what is wrong, and the cause; leave it out if `docs/backlog/` already
records it.

Do not leave out problems as minor; someone else decides what to fix. If there
is a reason to keep the code as it is, give it. If the change you propose would
leave the code harder to read, verify, or change than it is now, say so. Verify
each claim against the code. Order by harm.

End with the changed files you did not read in full.
