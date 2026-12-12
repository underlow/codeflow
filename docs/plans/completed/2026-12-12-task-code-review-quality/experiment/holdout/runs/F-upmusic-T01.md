# Review: UpMusic T01 (a2ddc18b..131b1dcb), prompt F

Paths are relative to `Packages/UpMusicData/` unless they start with `docs/`. Line numbers are at 131b1dcb.

## Problems (by harm)

1. **`expectCommandFailure` works only on a `DatabaseErrors` that has never sent anything, and when that is not true it fails with a misleading result.**
   `Tests/UpMusicDataTests/ErrorStreamTestSupport.swift:24-32`, `:19-22`; `Sources/UpMusicData/DatabaseErrors.swift:42-45`.
   `DatabaseErrors.subscribe()` replays `latest` to every new subscriber. `reportedErrors` sends a `CocoaError` marker into the same channel, so after one call `latest` is that marker. If the helper is called a second time on the same `errors`, the new stream gets the old marker first, `errorsBefore` returns `[]`, and the check reports "no error sent" even though the failure was sent. This is why `CommandFailureTests.swift:45-49` builds a second `PlaylistModelSetup` (`undo`) instead of reusing `setup`, and why `RatingsTests.swift:183-195` writes the helper's body out three times by hand with one stream (problem 6). The test gives no hint of this rule.
   Fix: subscribe without the replay (or skip values up to and including the replayed `latest`), or make the helper take the stream from the caller. At the least, add a comment on the helper saying it needs a fresh `DatabaseErrors`.

2. **The refusal list in `ModelCommand.failure` is a second copy of "which errors are refusals". Most of its entries can never reach it, and it does not match `ModelRead`'s list.**
   `Sources/UpMusicData/ModelRead.swift:30-38` (command list), `:9-12` (read list: only `LyricsReadError`).
   `LibraryError`, `SchemaError`, `PlaylistError`, `SmartCollectionError` and `BackupRefusal` are declared in `UpMusicData` (`LibrariesTypes.swift:33`, `SchemaSupport.swift:3`, `PlaylistTypes.swift:32`, `SmartCollectionTypes.swift:23`, `Backup.swift:5`). The wrapped closures only call storage, and storage (`UpMusicDataStorage`) cannot throw those types. Every model throws them outside the wrapper, for example `Backup.swift:42/71` (`refuseDatabaseFile` runs before `command.run`) and `Ratings.swift` `invalidRating`, which is checked before the call. The storage package throws `UserDataError` only in `PlaysStorage.swift:97/120` and `RestoreRefusal` only in `RestoreCheck.swift:24`, and neither file is behind this wrapper. I did not check whether any wrapped storage call can throw `SmartRule.Problem`. A reader therefore assumes these refusals come out of storage calls when they do not. Whoever adds a refusal type also has to decide whether to add it here, and then a third time to `ModelRead`.
   Fix: keep only the entries that a wrapped call can actually throw (`CancellationError`, plus any refusal the storage package really throws), or merge the two lists (problem 3). Reason to keep the list: the task asks that refusals "pass unchanged", and the list protects against a future storage refusal. If it stays, add a comment saying it is defensive.

3. **`ModelCommand` and `ModelRead` do the same job: run one storage call, let cancellation and refusals through, send everything else and throw the returned `LibraryDatabaseError`. They are written twice and differ only in the pass-through list.**
   `Sources/UpMusicData/ModelRead.swift:3-17` and `:19-39`.
   Fix: use one type with one refusal list. Keep the second (synchronous) `run` overload for `Backup`. If the two must stay separate, have `ModelRead.run` call the shared `failure` mapping.

4. **Read methods build a new `ModelRead` on every call by reaching into `ModelCommand.errors`, unlike the other models, which keep one.**
   `Sources/UpMusicData/Libraries.swift:50`, `:139`; `Ratings.swift:64`; `Schemas.swift:47` (uses its separate `errors` field while it also holds `command`, `Schemas.swift:8/11`).
   Other models build the reader once in `init` and store it: `FilesRootSummaries.swift:20`, `LibrarySummaries.swift:22`, `MusicSearch.swift:22`, `PlaysHistory.swift:20`, `Problems.swift:18`, `TrackInformation.swift:29`. Using `command.errors` only to build a reader makes `ModelCommand` serve as the holder of `errors`.
   Fix: store `private let read: ModelRead` beside `command` in `Libraries`, `Ratings` and `Schemas` (or use one combined type, problem 3).

5. **`command` and `commands` sit next to each other in the same types, differ by one letter, and the names do not say that `command` reports storage failures.**
   `Sources/UpMusicData/Libraries.swift:7` and `:12` (`commands = CommandQueue()`); `Ratings.swift:21-22`; `FileWrites.swift:34`, `:37`; `AppStateModel.swift:11-12`. The type name `ModelCommand` (`ModelRead.swift:19`) also suggests a command, but the type wraps a storage call inside a command.
   Fix: rename it, for example the type to `CommandStorageCall`/`StorageFailures` and the field to `storageCall`/`reported`.

6. **`RatingsTests` and `AppStateModelTests` repeat the body of `expectCommandFailure` by hand.**
   `Tests/UpMusicDataTests/RatingsTests.swift:183-195` (three copies); `AppStateModelTests.swift:39-43`; helper at `ErrorStreamTestSupport.swift:24-32`.
   Ratings repeats it because of problem 1. AppState repeats it because the helper takes an `Error` and uses only `String(describing:)`, while the GRDB text is not known in advance.
   Fix: once problem 1 is fixed, have the helper take the expected text, or a predicate on it, and return the thrown error. Then all of these can use it.

7. **The save steps in `PlaylistCommands` are written out five times even though a helper that does the same thing already exists, and `PlaylistChanges.save` and `SmartCollectionCommands.save` are duplicates of each other.**
   Duplicated steps (`rows` → `command.run` → `saving.finish` → `throw PlaylistError.gone`): `Sources/UpMusicData/PlaylistCommands.swift:28-30` (rename), `:38-40` (delete), `:72-74` (remove), `:91-93` (move), and a variant at `:55-57` (add, which needs the ids). The same steps already exist as `private func save` in `PlaylistChanges.swift:63-69`, an extension of the same type, but it is `private` to that file. `SmartCollectionCommands.swift:140-146` is the same function except for the error it throws. This task grew each copy from one line to three by splitting out `rows` so that `command.run` can wrap the call. Any later change to the save steps now has to be made in six places.
   Fix: move one `save(_:sending:gone:_:)` into a shared place, for example `CollectionsSaving` taking a `ModelCommand` and the gone error, and call it from rename, delete, remove, move and both `apply`s.

8. **`PlaylistCommands.insert` and `SmartCollectionCommands.insert` repeat the same insert-collection steps.**
   `Sources/UpMusicData/PlaylistCommands.swift:97-104`; `SmartCollectionCommands.swift:130-138`. Both build a `NewCollection`, run `command.run { storage.insertCollection(..., CollectionsSaving.addedRows(library:)) }`, call `saving.finish` with an `.added` message, and throw `LibraryError.libraryNotFound`. They differ only in kind, rule and entries.
   Fix: one shared insert that takes the `NewCollection`. This was there before the task, but these files are in scope.

9. **`SmartResults` handles storage failures in a different way from every other model, and holds two `SmartResultsHandling` values whose names do not explain the split.**
   `Sources/UpMusicData/SmartResults.swift:27-33`, `:50-61`.
   The other models wrap each storage call at the call site. `SmartResults` instead wraps the whole storage in a decorator (`SmartCommandStorage`) and builds a second `SmartResultsHandling` on top of it. `background`, `wrapped` and `handling` do not say that `handling` is the command path that reports failures, while `background` is the loop and minute-check path, which reports through `ReceiverLoop`/`SmartMinuteCheck`.
   Reason to keep: `SmartResultsHandling` is shared by commands and background work, so the call-site approach would need a flag. If it stays, rename `handling` → `commandHandling` and `background` → `backgroundHandling`, and add one line on why there are two.

10. **The filesMode test copies the assembly's wiring of `Ratings` to `FileWrites` instead of using it.**
    `Tests/UpMusicDataTests/RatingsTests.swift:273` repeats `Sources/UpMusicData/DataLayerWritingModels.swift:56` (`{ try await fileWrites.queue($0, target: $1, tracks: $2).value }`). If the assembly changes how `Ratings` reaches `FileWrites`, for example by wrapping the closure, this test keeps passing on its own copy. The task asks for "as the assembly wires them".
    Fix: move the closure into a small function, for example a static `Ratings.queueing(into: FileWrites)` or a helper in `DataLayerWritingModels`, and call it from both places.

11. **The new `testDatabaseErrors()` helper does not replace the many identical inline constructions.**
    `Tests/UpMusicDataTests/ErrorStreamTestSupport.swift:15-17` versus `FileWritesFakes.swift:231`, `FileWritesMoveTests.swift:81`, `FilesMembershipTestFixture.swift:17`, `FilesRootSummariesTests.swift:92`, `LibraryCollectionsFileValuesTests.swift:18`, `LibraryCollectionsPlaylistTests.swift:25`, `LibraryCollectionsSmartTests.swift:25`, `LibraryMembershipTestFixture.swift:17`, `LibrarySummariesTests.swift:217`, `LibraryTrackListChangeTests.swift:16`, `ListenSendingFakes.swift:248`, `LyricsOperationsSupport.swift:70`. All of them build `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))`.
    Fix: use `testDatabaseErrors()` in those places, or note that the old ones stay out of this task's scope.

12. **A write failure is stored in a struct named for reads, and only one write honours it.**
    `Tests/UpMusicDataTests/CollectionsFakes.swift:26` (`CollectionsReads.renameFailure`), `:91-93` (only `setName` throws it). The fake already has a write-outcome mechanism (`FakeWriteOutcome`, `answerWrites`).
    Fix: put the failure into the write-answer mechanism, for example a `.failed(Error)` outcome applied to writes, or at least into a field that is not in `CollectionsReads`.

13. **Command-failure tests are split across two kinds of file with no rule for which goes where.**
    `Tests/UpMusicDataTests/CommandFailureTests.swift:8-50` has the Libraries, Schemas and Collections tests. The Ratings, SmartResults, Backup, AppState and FileWrites ones are in their model test files (`RatingsTests.swift:180,266`, `SmartResultsTests.swift:86`, `BackupTests.swift:55`, `AppStateModelTests.swift:22`, `FileWritesTests.swift:52`). `libraryDatabaseErrorDescribesItselfByItsMessage` (`CommandFailureTests.swift:52-56`) tests `DatabaseErrors.swift` but is not in `DatabaseErrorsTests.swift`.
    Fix: put each model's test in that model's test file, and move the description test to `DatabaseErrorsTests.swift`.

14. **`ModelCommand` is in a file named `ModelRead.swift`.**
    `Sources/UpMusicData/ModelRead.swift:19-39`. The `internal import UpMusicDataStorage` at `:1` was added only for `ModelCommand`'s refusal list. The task says "next to `ModelRead`", which can be read as the same file. If the types are not merged (problem 3), a `ModelCommand.swift` would be easier to find.

15. **A raw mode code in a new assertion.**
    `Tests/UpMusicDataTests/ModeSwitchStorageTests.swift:14` (`fixture.mode() == 2`). The fixture returns the stored `Int64` (`:287`), so `2` does not say which mode it is. The same test already uses `== 1` and `== 3` (`:17`, `:25`).
    Fix: compare with the named mode's raw value, or have `mode()` return `UserDataMode`.

16. **A continuation line keeps the indentation it had before it was wrapped.**
    `Sources/UpMusicData/Libraries.swift:170-171`: `messages:` is still aligned to the old column after the call moved into the `command.run { }` block.

## Files read in full (at 131b1dcb)

Sources: `ModelRead.swift`, `DatabaseErrors.swift`, `SmartResults.swift`, `Collections.swift`, `PlaylistChanges.swift`, `SmartCollectionCommands.swift`, `Backup.swift`, `AppStateModel.swift`. Read through the diff hunks plus surrounding parts: `Libraries.swift` (lines 1-60, 130-230), `PlaylistCommands.swift`, `Ratings.swift` (all except lines 40-60, which are in the diff), `Schemas.swift` (1-50 plus hunks), `FileWrites.swift` (hunks), `DataLayerAssembly.swift` and `DataLayerWritingModels.swift` (hunks). Also `docs/architecture.md` (Code/Tests/Data sections) and `AGENTS.md`.
Tests: `CommandFailureTests.swift`, `ErrorStreamTestSupport.swift`, and the diff hunks of `AppStateModelTests`, `AppStateStorageTests`, `BackupTests`, `CollectionsFakes`, `CollectionsPlaylistSupport`, `CollectionsSmartTests`, `FileWritesTests`, `LibrariesFakes`, `LibrariesMessageTests`, `ModeSwitchStorageTests` (lines 1-30), `RatingsTests`, `RestoreTestSupport`, `SmartResultsTests`.

## Searched for

`ModelRead(` uses in sources and tests; `errors.send(` in sources; `DatabaseErrors(databaseURL` in tests; where each refusal type is declared and thrown (including `UpMusicDataStorage`); `throw` in the Collections, Schemas, Libraries and SmartReconciliation storage; fake failure helpers (`failWrites`, `fail(`, `answerSaves`, `SmartSaveFailure`); `queueFileValues` wiring.

## Not done

I did not read in full: `Libraries.swift` lines 60-130 outside the hunks, the whole of `FileWrites.swift`, `DataLayerAssembly.swift`, and the unchanged parts of the changed test files (fixtures such as `WritesHarness`, `SmartResultsSetup`, `SchemasModel`). I did not check whether any wrapped storage call can throw `SmartRule.Problem`, so I make no claim about it in problem 2. I did not search the shell package for duplicate error-description code.
