Follow [reviewer.md](../references/reviewer.md).

First look for evidence that the recommended direction does not solve the
original problem. If you find none, say so.

Review `problem.md` for problems that would change its purpose, scope,
diagnosis, or a major choice.

Check that the recommended direction weighs three sides: usefulness (who needs
it and what they cannot do now, or for internal work which later changes or
checks become easier), effort to build and maintain, and effect on code quality.
Report a side that is missing or not supported by evidence, and a simpler option
the user was not shown. Distinguish evidence from assumptions; flag important
unknowns that could change the recommendation.

Check that the request, current behavior, desired result, scope, and exclusions
fit together. Test important claims against the repository and the ways users
reach the affected behavior. For a defect, check that the reproduction actually
shows the failure, the cause is supported by evidence rather than inferred, and
the correction scope covers other callers and the behavior to preserve. For new
work, check that the premises hold and that journeys consider input,
prerequisites, side effects, failures, and final state.

Out of scope: wording, and details that later documents can settle without
changing this one. If an explicit user decision looks wrong, report it as a
question for the user, not as a defect.
