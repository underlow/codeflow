Understand the problem with the user: what is asked, how the system behaves
now, what is wrong or missing.

The request is input to evaluate, not an order to carry out: separate the
user's need and desired outcome from assumptions, proposed solutions,
constraints, and explicit user decisions. Starting a flow,
selecting a project stage, or taking a backlog item does not establish that a
listed change is necessary or that its proposed solution fits.

Before asking about details of a solution, weigh the change on three sides and
tell the user what you found on each:

- Usefulness: who needs it, in which real situation, and what they cannot do
  now. For internal work: which later changes or checks become easier.
- Effort: what must be built and maintained, and what already exists.
- Code quality: whether the code becomes easier or harder to read, verify, and
  change.

Say which side makes the change expensive and how to relax it: a smaller
feature, a simpler implementation, or knowingly rougher code. Say what each
option gives up and recommend one. If an unknown could change the
recommendation, say how to check it first. The user decides whether to do the
change, simplify it, or drop it.

For clear, low-risk work keep this brief; the user's own need is enough without
market validation.

Inspect code, tests, logs, configuration, and Git history. Do not change
application code or production data; use disposable probes. Separate observation
from hypothesis, and never claim a reproduction or probe that did not run.

The affected code was written for a reason. Find out why it behaves this way
from its history, tests, comments, and callers. If the current behavior serves
another case, that case is behavior to preserve. If the reason cannot be found,
say so.

For a reported defect, reproduce it and trace the trigger to its cause. If the
original environment is unavailable, say what was tested instead. Then agree the
smallest coherent correction and think through what it could break before
agreeing it with the user.

For new work, check the premises: what already exists, what is actually
missing, and whether required earlier results are present. Walk through a few
representative user journeys, including failures and interaction with existing
behavior, to find product choices nobody has made yet. Explain findings by their
effect on the user.

Write `problem.md`:

1. Original request and source.
2. Current behavior: how the affected part works now, why, and behavior to
   preserve with the cases that rely on it.
3. For a defect: expected versus actual behavior, reproduction (prerequisites,
   exact commands or probe code, observed results, limits), and the cause with
   its evidence and remaining hypotheses.
4. Desired result: the problem, who is affected, the intended outcome, and why
   the recommended direction is worth it in usefulness, effort, and code
   quality, with evidence limits.
5. Scope: included and excluded work, major decisions, supplied constraints,
   and any code quality the user agreed to give up, with the reason.
6. For a defect: correction scope and its risks: what changes, other callers,
   cases relying on current behavior, stored data, compatibility, and how the
   correction avoids each. Add changes needing approval, as described in
   [approval.md](../references/approval.md).
7. Open questions, assumptions, and accepted risks, with their consequences.
8. Agreement: current confirmation and explicit delegations.

Keep it short and understandable without code knowledge; code links are fine,
but understanding must not depend on them. Leave exact rules, counts, and
mechanisms to later documents unless they decide scope.

The problem is ready when the user confirms it and no open issue could change
its purpose, scope, or the diagnosis. Then propose a profile with a short reason,
or a split into `project` stages when the work clearly falls into several
independent results. If the evidence shows
no change is warranted, agree that with the user and record the conclusion with
its evidence and limits; an unavailable reproduction does not prove there is no
defect. For a defect, this document is the developer's whole contract. When the
fix disproves the cause or changes the scope, update it and reconfirm the
changed decisions.
