Does the delivered change produce the agreed behavior through every supported
way to use it?

For each affected requirement and acceptance example, find the code users actually
reach. Check behavior that must stay the same or must not be added. Placeholders,
examples, and unused code do not deliver a requirement. Trace each supported
entry path through calls, data, configuration, and state changes to the result
the user sees. Check that no path still follows the old behavior or bypasses the
change.

Look for incorrect conditions, calculations, ordering, validation, error
handling, and recovery. Check what happens on cancellation, a later attempt, or
a different mode such as preview versus action. Follow values into their next
use when that use determines the result. Across components, check registration,
wiring, compatible values and errors, ownership, and state lifetime.

Report missing, incorrect, or unintended behavior with a concrete trigger and
consequence. Do not demand a safeguard without a reachable failure. Report every
behavior change the contract does not ask for, even if it looks harmless: the
user has not agreed to it. A change outside the plan that leaves behavior the
same is not a finding here.
