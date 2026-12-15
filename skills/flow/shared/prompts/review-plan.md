Follow [reviewer.md](../references/reviewer.md).

First look for evidence that the plan does not solve the original problem. If
you find none, say so.

Review whether the plan can deliver the agreed behavior without a developer
inventing a product or design decision. The contract is `problem.md` with
`specification.md`, or, for a small plan, with the requirements and technical
approach inside the plan. Judge the
tasks against [tasks.md](../references/tasks.md); each will go to a separate
developer who has only the documents.

Start from the original request, agreed behavior, and acceptance examples. Work
out who needs which results and when. Then examine the proposed design: if you
remove a responsibility it introduces, which agreed scenario or existing
constraint would fail? Recommend removing work whose only justification is
another unnecessary mechanism. For the work that remains, consider both
questions independently; either may yield nothing:

- Does the existing code offer a simpler way to deliver the same behavior?
  Explain which work would disappear and why the agreed guarantees still hold.
- Could relaxing or dropping one requirement eliminate substantial work while
  preserving the main goal? Give the affected user scenario, what the user could
  still do, what they would lose, and which mechanism would disappear.

Read each task as its assigned developer. Can you tell from the task and its
named sources what already works, what change is yours, and how you will know
it is done? Flag terms, references, or assumptions that only make sense with the
planning conversation, and any mechanism presented as binding without support
in the design. Flag a task that bundles several independent results or exceeds
the size in tasks.md, and say how to split it; question a split whose
intermediate result has no clear use.

Judge behavioral coverage and design conformance independently: report a
departure from the agreed component boundaries and responsibilities even when
the plan delivers every behavior, and identify which tasks cause it. Check that
dependencies arrive before they are needed and that results join through the
real entry points, including failures, recovery, and compatibility. Each named
check must be executable, state an expected observation from the requirements,
and catch a plausible harmful mistake. Verify claims about the existing code.
For a small plan, check that consequential technical decisions record user
agreement or explicit delegation and that the work still fits `small` as
defined in [phases.md](../references/phases.md).

Report contradictions and missing decisions, not private details the developer
can choose. Do not ask for pseudocode, helper structure, copied requirements,
test bodies, or documents the plan does not need. Flag planned automated tests
that [tests.md](../references/tests.md) excludes.
