# Audit: upmusic T02 (fdb0e9c8..c1e03255), ground truth, run 2

Paths are relative to `Packages/UpMusicData/`. S = `Sources/UpMusicData/`, T = `Tests/UpMusicDataTests/`.

1. S/Move.swift:34-35,49-50,54,56,83; S/MovePlanner.swift:6-8; S/FileDataMover.swift:6-7,12-14. Category: state in several places / inconsistent with sibling. The `storage` + `command` pair is held in three objects (Move, MoveReads, FileDataMover), and each wraps calls by hand. The sibling `SmartCommandStorage` (S/SmartResults.swift:28,50-61) wraps the storage protocol once. Better: one private `MoveStoring` decorator that runs every call through `ModelCommand`, built once in `Move.init` and passed down as `storage`. Then MoveReads, the `command` parameters and the per-call wraps go away. Harm: high.

2. S/MovePlanner.swift:10-20. Category: duplicated sequence. `try step { try await command.run { try await storage.X } }.get()` is written three times with only the call changed. Better: one generic `read(_:)` helper, or item 1's decorator plus a single `step` bridge. Harm: medium.

3. S/FileDataMover.swift:23 vs S/MovePlanner.swift:10-11. Category: duplication / one rule in two places. The same `libraryRoots()` read goes through the wrapper in two places in two different ways: `command.run` directly, and through `MoveReads`. Better: one wrapped storage (item 1). Harm: medium.

4. S/MovePlanner.swift:6-21. Category: wrong home / naming. `MoveReads` lives in MovePlanner.swift, but the run phase also uses it (S/MoveGroupsRun.swift:8,148,165) for stale-target and covering checks, not just for planning. Better: its own file, or none (item 1). Harm: low.

5. S/MovePlanner.swift:7-8. Category: visibility wider than needed. `MoveReads.storage` and `.command` are internal `let`s, but only its own methods read them. Better: `private let` with an init. Harm: low.

6. S/MoveRun.swift:40; S/MovePlanner.swift:26. Category: wrong owner / reach-through. MoveRun gets the run-phase storage access from `planner.reads`, so `MovePlanner.reads` must stay internal and the run depends on the planner's internals. Better: inject the (wrapped) storage into MoveRun directly, as before, or use item 1. Harm: low.

7. S/MoveGroupsRun.swift:177-179 vs S/MovePlanner.swift:11,15,19. Category: one rule decided in several places. The sync-to-async `step { }.get()` bridging is done both inside `MoveReads` (for reads) and in `MoveGroupsRun.moveData` (for the data move). Callers now see a mix of sync wrapped reads and async calls they bridge themselves. Better: bridge at one level, either all in the run or all in the storage adapter. Harm: low.

8. S/LyricsResultStore.swift:29,63,76,100. Category: duplication / inconsistent with sibling. All four storage calls are wrapped one by one with `command.run`. Better: wrap `LyricsStoring` once (a decorator, like `SmartCommandStorage`) and keep the store's body as it was. Harm: medium.

9. S/LyricsModel.swift:29-30; S/LyricsResultStore.swift:16-18. Category: one dependency passed twice / mode parameters. `LyricsResultStore` gets `errors:` and also a `report:` closure that is just `errors.send`. The same object comes in through two parameters. Better: pass `errors` only and send `LyricsSavingProblem` through it inside the store, or inject a ready `ModelCommand`. Harm: medium.

10. S/LyricsResultStore.swift:16-18 vs S/FileDataMover.swift:12 and S/LyricsModel.swift:27 (`LyricsReading(modelRead:)`). Category: inconsistency. The new code builds wrappers in two ways. LyricsResultStore and Move take `errors` and build their own `ModelCommand`. FileDataMover (and the siblings PlaylistCommands and SmartCollectionCommands) take an injected `command`. Even inside LyricsModel, the reader gets an injected `ModelRead` while the store builds its own. Better: one way, by injecting the wrapper. Harm: low.

11. S/LyricsResultStore.swift:34,66,103 vs S/MoveRun.swift:115-117 (used at S/MoveGroupsRun.swift:142,168 and S/MoveRun.swift:70). Category: one rule decided in several places. The error-to-reason-text rule ("the sent error's message") uses `"\(error)"` in Lyrics and `localizedDescription` (via `MoveRun.describe`) in Move. Both only work because `LibraryDatabaseError` makes the two equal. Better: one shared `reason(for:)` (or `.message`) used by both. Harm: medium.

12. S/LyricsResultStore.swift:33-35,65-67,102-104. Category: duplicated catch tail (pre-existing). The `catch { return .failed("\(error)") }` tail is repeated three times. Better: one helper that runs a storage call and maps a failure to `.failed`. Harm: low. Pre-existing.

13. S/LyricsResultStore.swift:30,101. Category: magic value duplicated (pre-existing). The literal `"The track is no longer in the library."` appears twice. Better: a static constant or an outcome case. Harm: low. Pre-existing.

14. S/MoveRun.swift:115-117. Category: trivial wrapper (pre-existing). `describe` is only `error.localizedDescription`, yet it is a static of MoveRun that MoveGroupsRun calls. Better: inline it, or make it the single rule from item 11. Harm: low. Pre-existing.

15. T/MoveFakes.swift:143-145; T/MoveRunFixture.swift:31-34; T/MoveRequestCheckTests.swift:10-13 vs S/Move.swift:54-57. Category: duplicated wiring in tests. The tests rebuild Move's internal object graph in three places (MoveReads, MovePlanner, MoveRun, and a second FileDataMover with its own `ModelCommand`). `MoveModel.fileData` is not the instance inside `move`, so T/MoveTests.swift:110-146 tests a separate copy. Better: one factory that builds the graph, used by both Move and the fixtures, or expose the fixture's parts from one place. Harm: medium. Partly pre-existing.

16. T/MoveFakes.swift:29,36-37,53,64,69-81. Category: inconsistent fake failure knobs / misleading name. FakeMoveStorage now has three failure mechanisms: a global `fail(Bool)`, `failDataMove(of:)`, and the new `failMemberRead(at:after:)`. The new one is keyed by the exact queried `Set` (`[[path]]`), so a read of a set that only contains the path does not fail, and `at path` suggests otherwise. The sibling `FakeLyricsStorage.failOnce(Call)` (T/LyricsFakes.swift:10,61) uses a uniform per-call shape. Better: a per-call failure (`failOnce(.memberTrackPaths)`), or match by `contains`. Harm: medium.

17. T/MoveFailureTests.swift:41. Category: magic value / brittle test. `after: 1` encodes how many member reads planning does internally before the stale check. Better: fail per call kind or by phase, or name the count. Harm: low.

18. T/MoveFailureTests.swift:70-107 vs T/MoveRunTests+Renames.swift:121-150 and T/MoveRunRequestTests.swift:42-60. Category: overlapping tests / wrong suite. The new data-failure test repeats the existing scenarios (first file's data fails, the second stays `.databaseFailed`, retry ids `[4]`) instead of extending them with the stream assertion. Better: add the error-stream expectation to the existing tests. Harm: medium.

19. T/MoveFailureTests.swift:57,74; T/MoveRunRequestTests.swift:46-47. Category: copy-paste fixture. `MoveRequest.Pair(path: x.source.string, to: x.target.string, keptHistoryIDs: [4])` is built by hand three times, although `MoveRunFixture.moving` exists (T/MoveRunFixture.swift:65). Better: `moving(_:to:kept:)` on the fixture. Harm: low.

20. T/MoveFailureTests.swift:61-63,81-83; T/MoveRunRequestTests.swift:56-58; S/MoveGroupsRun.swift:140-141. Category: duplicated literal / restating production. The same failed-data-move `MovedFile` literal (`dataMoved: false, previousTargetHistoryIDs: [], dataMoveFailed: true, retryKeepingHistoryIDs: ...`) is written out again in each test. Better: a fixture helper `failedMove(paths, retry:)`. Harm: low.

21. T/MoveFailureTests.swift:95-98 vs T/MoveReplayTests.swift:83-91. Category: duplicated sequence. Two hand-written reverse-request builders do the same `recordedMembers.map { Paths(source: $0.target, target: $0.source) }`. They differ in history-id source, `movesData`, and explicit vs default `companionOptions: [:]`. Better: one shared test builder with parameters. Harm: low.

22. T/MoveReplayTests.swift (whole new suite) vs T/MoveRunRequestTests.swift:75,96 and T/MoveRunTests.swift:189. Category: tests in the wrong suite / scattered. Replay tests already live in MoveRunRequestTests and MoveRunTests, and the new suite starts a third home. In the same way, `replaceRootStorageFailureIsSentAndThrown` (T/MoveTests.swift:87), the plan-read test (T/MoveFailureTests.swift:10), and the lyrics store tests (T/LyricsResultStoreTests.swift:97-123) are spread out, while the T01 sibling cases sit in T/CommandFailureTests.swift. Better: one home per concern. Harm: low.

23. T/MoveFailureTests.swift:12-13,22-27,37-41. Category: copy-pasted setup. The same `audio(["A.wav"])`, `members(["A.wav"])`, `errors.subscribe()`, `failMemberRead` preamble opens three tests. Better: a small local helper. Harm: low.

24. T/MoveFailureTests.swift:15,28,42,59,79,100,117. Category: inconsistent entry points. One suite mixes `run.run(...)`, a hand-built MoveRun, and `run.model.move.move(...)` (the real Move), so tests that look the same exercise different wiring. Better: one path, the real `Move`, unless the test needs the hand-built run. Harm: low.

25. T/MoveFailureTests.swift:8; T/LyricsResultStoreTests.swift:104,121; T/ErrorStreamTestSupport.swift:29. Category: duplicated idiom. The expected database line `String(describing: SomeFakeError())` is computed separately in each place: a suite property, two inline copies, and inside `expectCommandFailure`. Better: one helper `databaseLine(for:)` next to `reportedErrors`. Harm: low.

26. T/LyricsResultStoreTests.swift:99,111 vs :88-89 and every sibling test (:126...). Category: inconsistency, plus pre-existing machinery for nothing. The new tests call `Shelf()` directly, while all siblings use `withShelf`. `withShelf` itself only calls `body(Shelf())`, so it adds nothing (pre-existing). Better: remove `withShelf` and construct `Shelf()` everywhere. Harm: low. `withShelf` is pre-existing.

27. T/LyricsModelCommandTests.swift:47,51. Category: asserting what the test wrote. The test arms `failOnce(.tags)` and then checks that the fake still throws, to prove the read was skipped. It checks the fake's own leftover state, not behaviour. Better: assert on a recorded call count or a call log from the fake. Harm: low.

28. T/FileWritesMoveTests.swift:81,84. Category: inconsistency / duplicated helper. In one fixture, FileWrites gets an inline `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))` and Move gets a separate `testDatabaseErrors()`. That is two error hubs and two spellings of the same helper (39 inline copies in tests). Better: one shared `testDatabaseErrors()` instance per fixture. Harm: low. The inline form is pre-existing.

29. T/LRCLIBClientTests.swift:259,268,273. Category: naming / shadowing. The local `let queries = try queries(in:path:)` shadows the new helper method of the same name. Better: name the helper `requestQueries` or the local `sent`. Harm: low.

30. T/LyricsOperationsTests.swift:13-26. Category: duplicated construction. `LyricsAnswer.lyrics(Lyrics(lines: [.init(text: "Song")], source: source))` is written in both loops. Better: a local `answer(_ source:)` closure. Harm: low.
