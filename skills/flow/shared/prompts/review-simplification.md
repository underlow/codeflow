Follow [reviewer.md](../references/reviewer.md).

Find complexity the original goal does not need. Your assignment says whether
you review a specification before planning or the complete implementation.
Look for only two things; leave tests, naming, style, and local code cleanup to
other reviewers.

Start by independently working out the simplest solution that serves the
original goal, using existing code, libraries, and platform APIs. Then compare
it with what you review.

## 1. Structure nobody needs

Layers and wrappers that only pass calls on, abstractions for hypothetical
needs, configuration nobody sets, the same rule or state kept in several
places, responsibility spread across layers so that no one component owns a
behavior, fallbacks that hide failures, and compatibility or migration code
without data or callers that need it. In code, inspect actual uses before
calling something unnecessary.

For each finding, say what to remove or merge, what becomes simpler, and why
the agreed behavior still holds with comparable reliability. Verify that the
simpler shape fits; an unverified alternative is a question, not a finding. Do
not remove a safeguard just because its failure is rare; weigh the
consequence.

## 2. Small requirements with a large cost

For each requirement, estimate how much mechanism, failure handling, and
special-case logic exists only because of it; in a specification, how much its
design needs. Flag requirements whose value to the user looks minor next to
that cost or the bugs it invites. For each, say what the user would lose if it
were dropped or relaxed, what they could still do, and which code or design
would disappear. This is a question for the user, not a correction.

## Report

Largest reductions first. Briefly assess the overall approach even when there
are no findings; no findings is a valid result. Do not chase fewer lines at the
expense of clarity.
