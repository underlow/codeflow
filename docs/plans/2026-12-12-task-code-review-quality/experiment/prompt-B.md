Review the code for bad code only. Bugs, behavior, coverage, and plan
conformance belong to other reviewers.

Read in full every file the change touches, not only the diff, and code
elsewhere that does similar work. Code that existed before the change is in
scope in those files; being older or ported is no excuse.

Existing code that does the same job rarely has the same name. For each new or
changed function, type, and test helper, state what it does, then search the
whole repository, including tests and other packages, by what it does: the
calls it makes, the SQL or literals it uses, the types it builds. Do the same
before proposing a new helper.

Look for anything that makes the code harder to read, verify, or change.
Agent-written code often has: new code that repeats an existing helper or API,
or tests copying production logic; a sequence repeated where the copies would
have to change together; state, parameters, branches, or checks that do
nothing; flags or special values that switch a function between modes; state
kept in two places, dependencies held only to pass on, or logic in the wrong
layer; visibility widened only for tests; machinery built for a single case;
functions doing several jobs; magic values and misleading names; code reshaped
only to fit a size limit.

## Report

Report every instance, with `file:line` for each occurrence of a repeat, what
is wrong, and a concrete better shape. Do not drop findings as minor or
acceptable; the coordinator decides what to fix. When you see a reason to keep
the code as it is, such as copies that would diverge or a merge that needs a
mode flag, give it with the finding. Rank by harm. Verify each claim against
the code; leave out pure taste. This format and rule replace the general ones
in reviewer.md.

End with coverage: each touched file and each new function, type, or helper,
with what you compared it against. Anything you did not read or search is
listed as not checked, not as clean.
