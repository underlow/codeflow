# F — UpMusic T02 (fdb0e9c8..c1e03255)

Paths are under `Packages/UpMusicData/` unless noted; line numbers are at c1e03255.

## Problems

1. **One rule (move storage calls go through `ModelCommand`) is written three ways, and none follows the existing wrapper pattern.**
   - `Sources/UpMusicData/MovePlanner.swift:6-21`: `MoveReads` wraps three reads as `step { command.run { storage.x } }`.
   - `Sources/UpMusicData/FileDataMover.swift:23` and `:28-30`: inline `command.run` around `libraryRoots()` and the data move. The `libraryRoots` call repeats `MoveReads.libraryRoots` in its async form.
   - `Sources/UpMusicData/Move.swift:83-87`: another inline `command.run` in `replaceRoot`.
   - Three holders each keep their own `storage` and `command` pair: `Move.swift:34-35`, `FileDataMover.swift:6-7` and `MovePlanner.swift:7-8`.
   - The codebase already solves this once in `Sources/UpMusicData/SmartResults.swift:28` and `:51-62`. `SmartCommandStorage` conforms to the storage protocol and wraps each method, so call sites stay plain.

   Fix: add a private `MoveCommandStorage: MoveStoring` with the same shape and build it once in `Move.init`. Pass it as `storage` to the planner, `FileDataMover` and `replaceRoot`. `MoveReads` then only adds `step`, and `FileDataMover` and `Move` stop holding `command`.
   Reason to keep: the task's L3 rule says "at the call itself". A wrapping storage still wraps each call, so it meets that rule.

2. **`MoveReads` is in the wrong file and more visible than it needs to be.**
   - It is declared in `Sources/UpMusicData/MovePlanner.swift:6-21`, but the run side uses it too: `Sources/UpMusicData/MoveGroupsRun.swift:8`, `:148` and `:165`.
   - `MoveRun` gets it by reaching into the planner (`Sources/UpMusicData/MoveRun.swift:40` uses `planner.reads`). That only works because `MovePlanner.swift:26` exposes `let reads`.
   - Its `storage` and `command` (`MovePlanner.swift:7-8`) are internal, but nothing reads them outside the type. A grep for `reads.storage` and `reads.command` finds nothing.

   Fix: move `MoveReads` to its own file. Make the two members private and add an explicit init. Give `MoveRun` its reads directly instead of through `planner.reads`.

3. **The failure text is built two ways for the same error.**
   - Move uses `MoveRun.describe` (`localizedDescription`) at `Sources/UpMusicData/MoveRun.swift:115-117`, called at `MoveRun.swift:70` and `MoveGroupsRun.swift:142` and `:168`.
   - The lyrics store uses `"\(error)"` at `Sources/UpMusicData/LyricsResultStore.swift:34`, `:66` and `:103`.
   - The task says both must equal the sent error's `message`. Both only do so because of how `LibraryDatabaseError` implements its description and localized description (`Sources/UpMusicData/DatabaseErrors.swift:4`).

   Fix: use one shared helper (or `.message` for `LibraryDatabaseError`) in both places.
   Reason to keep: the lyrics `"\(error)"` predates this task, and the task asked to keep `describe` unchanged.

4. **A catch that does nothing.** At `Sources/UpMusicData/LyricsResultStore.swift:75-80` the `catch` returns `.writtenToFile(lrc)`, which is exactly what the code after the `do` returns.
   Fix: write `_ = try? command.run { try storage.deleteFetchedLyrics(membershipID) }`, then `return .writtenToFile(lrc)`. This also makes it plain that the failure is ignored on purpose.

5. **One message is written twice.** The text "The track is no longer in the library." appears at `Sources/UpMusicData/LyricsResultStore.swift:30` and `:101`.
   Fix: make it one constant.

6. **The same dependency is injected in different ways, and the lyrics store gets the error sink twice.**
   - `LyricsResultStore` takes `errors:` and builds its own `ModelCommand` (`LyricsResultStore.swift:16-18`). `FileDataMover` takes a ready `command:` (`FileDataMover.swift:12`), as does `MoveReads`. `LyricsReading` takes a ready `ModelRead` (`LyricsModel.swift:27`).
   - `LyricsModel.swift:29-30` passes `inputs.errors` to the store twice: once as `errors:` and again inside the `report` closure.

   Fix: inject one way in all of these places (either `errors` or a ready command).
   Reason to keep the `report` closure: tests capture problems through it (`Tests/UpMusicDataTests/LyricsResultStoreTests.swift:50`, `LyricsOperationsSupport.swift:125`).

7. **`FakeMoveStorage.failMemberRead(at:after:)` is misleading and fragile.**
   - At `Tests/UpMusicDataTests/MoveFakes.swift:69-81` the failure is keyed on the exact set `[path]`. A read whose set contains `path` together with other paths does not fail, although the name "at path" says it should.
   - `after:` counts earlier reads of exactly that set. So `Tests/UpMusicDataTests/MoveFailureTests.swift:271` (`after: 1`) silently depends on the planner reading `{B.wav}` exactly once before the stale-target check. If the planner starts batching reads differently, the test either stops injecting the failure or fails in a confusing way.
   - The fake now has four separate failure knobs: `fail(_:)`, `failDataMove(of:)`, `failMemberRead` and `staleFirst` (`MoveFakes.swift:53`, `:57-64`, `:69`). `fail(true)` breaks both `replaceRoot` and every data move (`:98`, `:117`).

   Fix: match on `paths.contains(path)`, and name the call being counted (or count stale-check reads explicitly).

8. **Tests rebuild `Move`'s internal wiring, so they run different instances.**
   - `Tests/UpMusicDataTests/MoveRunFixture.swift:31-34`, `MoveFakes.swift:145` and `MoveRequestCheckTests.swift:10-12` each build their own `ModelCommand`, `MoveReads`, `FileDataMover` or `MoveRun`.
   - `MoveModel.fileData` (`MoveFakes.swift:129` and `:145`) is a second `FileDataMover`, not the one inside `model.move`.
   - `MoveRunFixture.run` executes a different `MoveRun` from `run.model.move`. `MoveFailureTests` mixes both: `:258` and `:309` versus `:272` and `:289`.

   Fix: build these through `Move` (or one factory shared with `Move.init`).
   Reason to keep: `run(saveSheet:)` overrides the sheet saver per call.

9. **One test fixture has two separate error sinks.** In `Tests/UpMusicDataTests/FileWritesMoveTests.swift:81` `FileWrites` gets an inline `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))`. At `:84` `Move` gets a separate `testDatabaseErrors()`. A test that subscribes to one sink never sees the other's errors.
   - The inline literal repeats `testDatabaseErrors()` (`Tests/UpMusicDataTests/ErrorStreamTestSupport.swift:15-17`). The grep finds it in about 20 other test files as well, for example `LyricsModelSupport.swift:144`.

   Fix: create one `errors` value in the fixture and pass it to both. Replace the inline literal with `testDatabaseErrors()`.

10. **A test replay builder looks like the app's undo but does a different job.**
    - `Tests/UpMusicDataTests/MoveReplayTests.swift:501-509` (`replay(_:)`) builds the reverse request differently from `Packages/UpMusicShell/Sources/UpMusicShell/MoveStep.swift:48-78` (`Replay`). It uses only the first group, turns every moved file into a pair (companions do not go to `companionOptions`), and ignores `dataMoveFailed`, `retryKeepingHistoryIDs` and `movesData`.
    - Because it is named `replay`, a passing N1–N3 test reads as proof that the app's undo works, which it does not show.
    - `MoveFailureTests.swift:325-328` builds a third reverse request inline.

    Fix: rename the helper (for example `reverseOfFirstGroup`) and state how it differs, or move `Replay` into the data layer (a separate decision).
    Reason to keep: the layer cannot import the shell, and the task requires the inline literal in `MoveFailureTests`.

11. **A test helper that does nothing, used in only part of the file.** `Tests/UpMusicDataTests/LyricsResultStoreTests.swift:88-90` (`withShelf`) is just `try await body(Shelf())`. The new tests at `:98` and `:111` call `Shelf()` directly, while the older tests use `withShelf`, so one file has two styles.
    Fix: remove `withShelf` and create `Shelf()` directly everywhere.

12. **A check whose failure would mislead.** `Tests/UpMusicDataTests/LyricsModelCommandTests.swift:100` calls the fake directly: `#expect(throws: FakeLyricsStorageFailure.self) { try bench.shelf.storage.tags(track) }`. It checks that the second injected failure was never used, meaning the next-to-track path did not read tags. If it fails, the report says "expected error not thrown" and nothing about a tag read.
    Fix: add a call counter or a pending-failures accessor to `FakeLyricsStorage`, and assert "tags not read" directly.

13. **A local variable shadows the helper it calls.** In `Tests/UpMusicDataTests/LRCLIBClientTests.swift:259` and `:268`, `let queries = try queries(in:path:)` gives the local variable the same name as the helper at `:273`.
    Fix: rename the helper, for example `sentQueries(in:path:)`.

14. **An unclear name.** At `Tests/UpMusicDataTests/MoveFailureTests.swift:238` the property `text` does not say what text it holds (the fake storage error's message).
    Fix: rename it, for example `storageFailureText`.

## Coverage

**Read in full at c1e03255:**
- Sources: `Move.swift`, `MovePlanner.swift`, `FileDataMover.swift`, `MoveRun.swift`, `MoveGroupsRun.swift`, `MoveRequestChecks.swift`, `LyricsResultStore.swift`, `LyricsModel.swift`, `ModelRead.swift` (`ModelCommand`), `DatabaseStep.swift`.
- Tests: `ErrorStreamTestSupport.swift`, `MoveFakes.swift`, `MoveRunFixture.swift`, `MoveFailureTests.swift`, `MoveReplayTests.swift`.
- Other: `UpMusicShell/MoveStep.swift` (the `Replay` part).

**Read in part:**
- `MoveFileChecks.swift:1-70`
- `MoveTests.swift:1-160`
- `LyricsResultStoreTests.swift:1-140`
- `FileWritesMoveTests.swift:60-95`
- `SmartResults.swift:20-100`
- `docs/architecture.md` (rules 9-25)

**Diff hunks only:** `DataLayerWritingModels.swift`, `MovePlanning.swift`, `LRCLIBClientTests.swift`, `LyricsModelCommandTests.swift`, `LyricsOperationsSupport.swift`, `LyricsOperationsTests.swift`, `LyricsTrackTests.swift`, `MoveRequestCheckTests.swift`, `MoveRunContentsTests.swift`.

**Searched for:**
- `ModelCommand` and `ModelRead` uses in Sources and Tests
- `command.run` and `step(` call sites
- `SmartCommandStorage`
- outside uses of `reads.storage` and `reads.command`
- the inline `DatabaseErrors(databaseURL:` test literal
- `LyricsReadError` throw sites
- `MoveStep.Replay`
- `withShelf` and `failOnce` helpers

**Not done:**
- No full read of the files listed above as "diff hunks only" or "read in part".
- No same-job search for each helper inside `LyricsModelCommandTests`, `LyricsOperationsTests` and `MoveRunContentsTests`.
- No check of other storage fakes for knobs that repeat `failMemberRead`.
