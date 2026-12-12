# Reference: upmusic T02 (fdb0e9c8..c1e03255), code-quality problems

Merged from audit-upmusic-T02-1 (A1) and audit-upmusic-T02-2 (A2), checked at c1e03255.
Paths relative to `Packages/UpMusicData/`. S = `Sources/UpMusicData/`, T = `Tests/UpMusicDataTests/`.

## Kept

R1. S/Move.swift:34,49,54-56,83-87; S/MovePlanner.swift:6-21; S/FileDataMover.swift:6-7,12,23,28-30. The `storage` + `command` pair is held in three objects (Move, MoveReads, FileDataMover), each wrapping calls by hand; `libraryRoots()` is wrapped in two places in two ways (FileDataMover inline, MoveReads). Sibling `SmartCommandStorage` (S/SmartResults.swift:50-61) wraps a storage protocol once. Harm: medium. Source: both (A1#1, A2#1, A2#3). Prescribed by task (the task requires wrapping "at the call itself" inside the `step` closures and FileDataMover).

R2. S/MovePlanner.swift:10-20. Three `MoveReads` methods repeat `try step { try await command.run { try await storage.X } }.get()`, only the call differs. Harm: low. Source: both (A1#2, A2#2).

R3. S/MovePlanner.swift:6-21. `MoveReads` lives in the planner's file but is also used by the run phase (S/MoveGroupsRun.swift:8,148,165), MoveFileChecks and MoveRequestChecks. Harm: low. Source: both (A1#3, A2#4).

R4. S/MovePlanner.swift:7-8. `MoveReads.storage` and `.command` are internal `let`s used only by its own methods. Harm: low. Source: both (A1#3, A2#5).

R5. S/MoveGroupsRun.swift:177-179 vs S/MovePlanner.swift:11,15,19. Sync bridging (`step {}.get()`) is done inside `MoveReads` for reads and at the call site for `fileData.move`; one run mixes both levels. Harm: low. Source: both (A1#10, A2#7).

R6. S/LyricsModel.swift:29-30; S/LyricsResultStore.swift:13,16-18. `LyricsResultStore` receives the same `DatabaseErrors` twice: as `errors:` and as a `report:` closure that is just `errors.send`. Harm: medium. Source: both (A1#5, A2#9).

R7. S/LyricsResultStore.swift:16-18 vs S/LyricsModel.swift:27, S/FileDataMover.swift:12, S/PlaylistCommands.swift:9. Helper `LyricsResultStore` builds its own `ModelCommand` from `errors`, while its sibling `LyricsReading` and the other helpers (FileDataMover, PlaylistCommands, SmartCollectionCommands) get the wrapper injected. Harm: low. Source: both (A1#6, A2#10).

R8. S/LyricsResultStore.swift:34,66,103 vs S/MoveRun.swift:115-117 (used at S/MoveRun.swift:70, S/MoveGroupsRun.swift:142,168). Error-to-reason text has two rules: `"\(error)"` in lyrics, `localizedDescription` in move; they agree only because `LibraryDatabaseError` makes them equal. Harm: medium. Source: both (A1#7, A2#11). Pre-existing.

R9. S/LyricsResultStore.swift:33-35,65-67,102-104. The `catch { return .failed("\(error)") }` tail is repeated three times. Harm: low. Source: both (A1#7, A2#12). Pre-existing.

R10. S/LyricsResultStore.swift:30,101. Literal "The track is no longer in the library." written twice. Harm: low. Source: both (A1#8, A2#13). Pre-existing.

R11. S/LyricsResultStore.swift:75-80. `do/catch` returns `.writtenToFile(lrc)` from both paths; the catch branch is redundant. Harm: low. Source: A1#9. Pre-existing.

R12. T/MoveFakes.swift:29,36-37,53,64,69-81; T/MoveFailureTests.swift:41. `FakeMoveStorage` has three failure knobs of different shapes (`fail(Bool)`, `failDataMove(of:)`, new `failMemberRead(at:after:)`). The new one is keyed by the exact single-element set `[[path]]` (name `at path` suggests any query containing it) and its `after: 1` count ties the test to how many member reads production does. Sibling `FakeLyricsStorage.failOnce(Call)` (T/LyricsFakes.swift:10,61) has one per-call shape. Harm: medium. Source: both (A1#13, A2#16, A2#17).

R13. T/MoveFakes.swift:143-145; T/MoveRunFixture.swift:31-34; T/MoveRequestCheckTests.swift:10-13 vs S/Move.swift:54-57. Tests rebuild Move's internal graph (MoveReads, MovePlanner, MoveRun, a second FileDataMover with its own ModelCommand) apart from `Move.init`; each wiring change must be repeated. (A factory used only by tests would break docs/architecture.md rule 4; a factory shared with `Move.init` would not.) Harm: medium. Source: both (A1#14, A2#15). Partly pre-existing.

R14. T/MoveFailureTests.swift:15,28,79,100 vs :42,59,117. One suite runs moves through the real `Move` (`run.model.move.move`) and through the fixture's hand-built `MoveRun` (`run.run`), so similar-looking tests exercise different wiring. Harm: low. Source: both (A1#15, A2#24).

R15. T/MoveFailureTests.swift:95-98 vs T/MoveReplayTests.swift:83-91. Two hand-written builders of the reverse request from a `MoveResult` (both mirror shell `MoveStep.Replay`). Harm: low. Source: both (A1#16, A2#21). Prescribed by task (literal reverse request written in the test).

R16. T/MoveFailureTests.swift:57,74; T/MoveRunRequestTests.swift:46-47. `MoveRequest.Pair(path: x.source.string, to: x.target.string, keptHistoryIDs: [4])` built by hand three times although `MoveRunFixture.moving` exists (T/MoveRunFixture.swift:65) without a kept-ids parameter. Harm: low. Source: both (A1#17, A2#19).

R17. T/MoveFailureTests.swift:61-63,81-83; T/MoveRunRequestTests.swift:56-58. The failed-data-move `MovedFile` literal (`dataMoved: false, previousTargetHistoryIDs: [], dataMoveFailed: true, retryKeepingHistoryIDs: [4]`) is written out three times. Harm: low. Source: both (A1#17, A2#20).

R18. T/MoveFailureTests.swift:70-90 vs T/MoveRunRequestTests.swift:42-60 and T/MoveRunTests+Renames.swift:121-150. The new data-failure test repeats existing scenarios (first file's data fails, retry ids `[4]`, second file stays `.databaseFailed`). Harm: low. Source: both (A1#18, A2#18). Prescribed by task (the task names this test and its contents).

R19. T/MoveFailureTests.swift:8; T/LyricsResultStoreTests.swift:104,121; T/ErrorStreamTestSupport.swift:29. The expected database text `String(describing: SomeFakeError())` is computed separately in each place (:121 repeats :104 inline). Harm: low. Source: both (A1#20, A2#25).

R20. T/FileWritesMoveTests.swift:81,84. One fixture gives FileWrites an inline `DatabaseErrors(databaseURL:)` and Move a separate `testDatabaseErrors()`: two hubs and two spellings of the same helper. Harm: low. Source: both (A1#21, A2#28). Inline form pre-existing.

R21. T/LyricsResultStoreTests.swift:99,111 vs :88-90 and sibling tests. New tests use `Shelf()` directly while siblings use `withShelf`, which only calls `body(Shelf())`. Harm: low. Source: both (A1#22, A2#26). `withShelf` pre-existing.

R22. T/LyricsModelCommandTests.swift:47,51. The test proves the store read was skipped by checking that the fake's armed `failOnce(.tags)` still throws, i.e. asserts the fake's leftover state instead of recorded calls. Harm: low. Source: both (A1#23, A2#27).

R23. T/LRCLIBClientTests.swift:273-281. Helper `queries(in:path:)` reads like a getter but runs `#expect` on host and path for every request. Harm: low. Source: A1#25.

R24. T/LRCLIBClientTests.swift:259,268,273. Local `let queries = try queries(in:path:)` shadows the helper method of the same name. Harm: low. Source: A2#29.

## Rejected

- A1#4 / A2#6 (MoveRun reaches `planner.reads`, S/MoveRun.swift:40): MoveRun already uses `planner.pathChecks` and `planner.requestChecks` the same way; no new coupling beyond the existing pattern.
- A1#11 (FileDataMover covering sets vs `LibraryMarks.init`): the shared rule `coveringLibraries` is already one function; the set arithmetic yields different outputs (staysIn vs leaves/leavesEveryLibrary).
- A1#12 (libraryRoots read twice in recordMove → FileDataMover): performance/behaviour, not maintainability; FileDataMover's read is part of its stale-retry loop.
- A1#19 (subscribe/act/`reportedErrors` repeated seven times): `reportedErrors` is already the shared helper; the bracketed actions and assertions differ per test; taste.
- A1#24 (findCheck test in the command suite): `findCheckAnswersAtOnce` already lives there; placement follows the existing suite; taste.
- A1#26 (MoveRequestCheckTests computed `checks` builds a new DatabaseErrors per access): suite tests refusals only, which are not sent; nothing to observe; graph duplication covered by R13.
- A2#8 (wrap LyricsStoring once as a decorator instead of four `command.run`): per-call `command.run` is the dominant convention (Libraries, PlaylistCommands, Schemas, Ratings); SmartResults is the exception.
- A2#14 (`MoveRun.describe` trivial wrapper): it is the single named owner of the move's reason-text rule, used in three places; the task keeps it unchanged.
- A2#22 (replay/failure tests scattered across suites): each test sits in the suite of the unit it exercises (lyrics store tests in LyricsResultStoreTests, replaceRoot in MoveTests); taste.
- A2#23 (copy-pasted preamble in MoveFailureTests:12-13,22-27,37-41): the preambles differ in content and order; one or two shared fixture calls.
- A2#30 (LyricsOperationsTests:13-26 `LyricsAnswer` built in two loops): one-line expression twice in one test; taste.
