Follow [reviewer.md](../references/reviewer.md).

First look for evidence that the specification does not solve the original
problem. If you find none, say so.

Review `specification.md`. When asked to review only the agreed behavior, apply
the behavior part below; otherwise apply both.

## Behavior

Review the requirements for fidelity to the user's decisions and for complete
observable behavior. They must say what the product does, not prescribe code.
Check whether they prematurely commit to a way of solving the original problem
and thereby exclude materially better approaches.

For each consequential behavior, check entry conditions, expected result,
boundaries, failures, repetition, recovery, later state, and interaction with
other rules. Look for contradictions, examples no rule supports, missing
decisions, and text that materially different products could satisfy. Read code
only to verify a claim about current behavior. Do not invent product decisions;
point out missing user agreement instead. A repeated leak of implementation
detail is one finding.

Derive acceptance examples from what the requirements actually guarantee, not
from the proposed mechanism: R ID, initial state, actions, expected
observations, and what happens next. Report a missing guarantee as a gap instead
of guessing. Include the proposed examples in your response; if you were given
examples from an earlier review, recheck only those the changes affect.

## Design

Review whether the design can satisfy the requirements and gives a developer
enough direction without inventing consequential architecture. Consider
materially different approaches and explain any concrete reason to reconsider
the choice.

Trace important requirements and acceptance examples through the components:
entry points, changes from the current system, state ownership and lifetime,
shared contracts, and flows through success, failure, cancellation, recovery,
and later use. Verify claims about existing code. Report missing mechanisms,
incompatible contracts, ownership gaps, and any narrowing or change of required
behavior. An unresolved product choice is a question for the user, not a design
fix.

Choose a main operation that spans components. At its most important boundary,
explain what the caller passes and which decisions it must make before the call.
Do those decisions belong to the caller? Explain why, even if the boundary is
sound. Check that the component interaction diagram agrees with the explanation
and that decisions about affected APIs, storage, compatibility, permissions, and
dependencies are covered. Report unnecessary layers or mechanisms with a simpler
alternative that meets the same requirements; flag a new module boundary only
when it adds a concrete maintenance or integration cost without hiding real
complexity.

Do not demand line numbers, file inventories, private signatures, task order, or
test bodies.
