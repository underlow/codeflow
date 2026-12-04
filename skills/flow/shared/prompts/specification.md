Agree the behavior and then the design of a feature with the user and record
both in `specification.md`. Scope comes from the agreed `problem.md`; do not
restate it. Keep each part proportional to the feature and write the document
after both parts are agreed.

## Behavior

Settle consequential product behavior in terms the user can follow without
code knowledge. Starting from the journeys in `problem.md`, explore normal use,
boundaries, failures, interruptions, recovery, later actions, and interaction
with existing behavior. Leave mechanisms to the design, but keep architectural
constraints the user stated. Describe current behavior as the user observes it:
no source paths, function or type names, code fragments, or internal control
flow.

Before presenting, read the behavior as the user would and replace
implementation material with the observable condition and outcome. Then ask:
could someone build materially different behavior that still satisfies this
text? Settle each such difference with a rule or an explicit allowed variation.
Do not invent numeric quality targets; a mechanism is not proof of an outcome.

When uncertainty or risk warrants it, have the agreed behavior reviewed with
the behavior part of [review-specification.md](review-specification.md) before
designing.

## Design

Design how the system will produce the agreed behavior: prepare a
recommendation, explain significant alternatives and risks, then agree the
approach.

Prefer the simplest design that meets current requirements. New layers,
configuration, recovery, compatibility, and migrations need a current requirement
or evidence from existing code or data, not a hypothetical future use. For a new
or changed module boundary, check that it hides real complexity from callers
rather than adding a pass-through layer.

Inspect the repository to find the actual entry points, components, state
owners, and integration boundaries the change reaches. For each consequential
behavior, name the responsible component, the state or shared contract behind
it, and the flow that produces it through success, failure, cancellation,
recovery, and later actions. Restating a requirement without mechanism or
ownership is not design. Verify uncertain dependency behavior with disposable
probes outside the application source, and do not present inferred behavior as
observed.

Explicitly discuss the effect on component contracts, state ownership and
lifetime, and external integrations, and every change listed in
[approval.md](../references/approval.md). Cover only what the change affects.

Settle a mechanism only when alternatives affect requirements, ownership,
lifecycle, a shared boundary, or compatibility. Leave private helpers,
signatures, call order, formulas, tasks, and test fixtures to later work unless
a shared contract requires them; do not require one helper or storage shape just
to make two paths agree. Resolve risks in decisions and shared contracts instead
of listing them.

Before presenting, privately map every consequential requirement and acceptance
example to a component and mechanism, and resolve any gap; do not put the map in
the document. Then delete paragraphs that only restate behavior. Do not narrow
or expand behavior to suit a mechanism; change the behavior part first.

## The document

1. Requirements grouped by user activity, each with an R ID, short title,
   conditions, observable results and transitions, and consequential
   exceptions. State each rule once and refer to it elsewhere. Add quality
   expectations with the conditions under which they hold, constraints, and
   existing behavior that must stay unchanged. Put brief rationale next to the
   requirement it explains.
2. Acceptance examples: A ID, R IDs, initial state, action, and expected result.
   Keep examples small and fixed (no current dates or folder counts).
3. Existing system: the actual entry points, components, and ownership
   involved, named concretely (package, type, or representative file) so
   planning can find them.
4. Design: changed responsibilities and a component interaction diagram showing
   participants, information flow, and owners of important state; each
   consequential state value with its owner, readers, lifetime, transitions,
   reset, and handling of stale or concurrent results; shared contracts as
   conceptual shapes with meaning, owner, validation, failure and cancellation
   behavior, and compatibility; a few end-to-end flows referencing R IDs.
5. Decisions: stable IDs, the choice, brief rationale, and alternatives only
   where they explain a real tradeoff, with accepted tradeoffs beside them.
6. Changes needing approval, as described in
   [approval.md](../references/approval.md).
7. Open matters, assumptions, and allowed variation, with their consequences.
8. Agreement: the confirmed version, explicit delegations, and a short summary
   of later changes. Confirming an earlier version does not confirm changed
   behavior.

Omit sections the feature does not need. Leave out line-number walkthroughs,
file inventories, and delivery order.

The specification is ready when the user confirms the current version and every
consequential question is resolved or explicitly delegated as an
implementation choice; never defer one silently. Local repairs within agreed
contracts need no new approval; renew the agreement when a binding decision
changes.
