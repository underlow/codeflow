Follow [reviewer.md](../references/reviewer.md).

Review the complete change for the focus described in the supplied aspect files;
one reviewer may cover several aspects. Read surrounding callers and consumers,
not only the diff.

Take expected behavior and binding decisions from the contract named in your
assignment. Follow each affected user action through its
entry points, inputs, state, errors, and the result the user sees. When you are given earlier findings,
check them and any newly affected behavior.

For a bug fix, check that the cause is corrected and nearby behavior still
works; a vanished symptom is not enough. Rerun the original reproduction when it
is safe, or say why not.

Leave out unsupported preferences, unrelated pre-existing problems, and
speculative optimizations.
