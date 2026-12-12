# Score: upmusic T01, runs D and F

Reference: reference-upmusic-T01.md, 37 kept items before this scoring (R1-R37); R38 added from run F.

## Run D

1. Refusal list in two places, central list of every model's types: hit R3 (also R1's differing lists).
2. Two wrappers do the same job; reads build `ModelRead` from `command.errors`; Schemas keeps both: hit R1, R6, R7.
3. PlaylistCommands repeats `save` four times inline: hit R11.
4. `save`/`insert` copied between playlist and smart commands: hit R12, R13.
5. SmartResults two `SmartResultsHandling` with unclear names; only model wrapping via a decorator: hit R10, R9.
6. Fake stores write failure among reads, covers one write: hit R26.
7. RatingsTests repeats `expectCommandFailure` three times: hit R22.
8. `testDatabaseErrors()` beside inline copies; `reportedErrors` repeats LoudnessTests/PlaysFakes drains: hit R24, R25.
9. L1 test copies the assembly's wiring closure: hit R32 (source line cited as DataLayerWritingModels.swift:115-116; actual :56-57).
10. Collections failure test builds the same setup twice: hit R31.
11. Two `run` overloads, sync one has one caller: hit R4.
12. Rule 25 placed before rule 24 in docs/architecture.md: false. Rule numbers in that file are not in order by design (22 after 5, 23 after 9, grouped by section); 25 sits in the Data section as the task asks. Not a code problem.

## Run F

1. `expectCommandFailure` works only on a `DatabaseErrors` that has not sent anything (replayed `latest` marker): new, valid. Verified: `subscribe()` yields `latest` (DatabaseErrors.swift:42-45); after one call `latest` is the marker, so a second call's `errorsBefore` returns `[]`. Explains the second setup in CommandFailureTests:45-49 and the inline copies in RatingsTests:184-195. Added as R38.
2. Command refusal list mostly unreachable, differs from `ModelRead`'s, must be updated per new type: hit R2, R3.
3. `ModelCommand` and `ModelRead` do the same job: hit R1.
4. Reads build a new `ModelRead` from `command.errors`; Schemas keeps separate `errors`: hit R6, R7.
5. `command` and `commands` side by side: hit R8.
6. RatingsTests and AppStateModelTests repeat `expectCommandFailure`: hit R22, R23.
7. PlaylistCommands save steps written out; `PlaylistChanges.save` and `SmartCollectionCommands.save` duplicates: hit R11, R12.
8. `insert` repeated in playlist and smart commands: hit R13.
9. SmartResults wraps via decorator unlike others; two handlings with unclear names: hit R9, R10.
10. filesMode test copies the assembly's wiring: hit R32.
11. `testDatabaseErrors()` does not replace inline copies: hit R24.
12. Write failure stored in reads struct, one write honors it: hit R26.
13. Command-failure tests split across two kinds of file; description test not in DatabaseErrorsTests: hit R27.
14. `ModelCommand` in `ModelRead.swift`; import added only for it: hit R5.
15. Raw mode code in new assertion: hit R36.
16. Continuation line keeps old indentation: hit R21.

## Summary

| Report | Findings | Kept items hit (of 37) | New, valid | False | Rejected-item findings | Hits of grown reference (of 38) |
|---|---|---|---|---|---|---|
| D | 12 | 16 (R1, R3, R4, R6, R7, R9, R10, R11, R12, R13, R22, R24, R25, R26, R31, R32) | 0 | 1 | 0 | 16 |
| F | 16 | 20 (R1, R2, R3, R5, R6, R7, R8, R9, R10, R11, R12, R13, R21, R22, R23, R24, R26, R27, R32, R36) | 1 (R38) | 0 | 0 | 21 |
