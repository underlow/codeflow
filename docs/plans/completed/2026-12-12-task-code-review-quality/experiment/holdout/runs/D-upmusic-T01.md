# Review: UpMusic T01 (layer command failures), a2ddc18b..131b1dcb

All paths are under `Packages/UpMusicData/` unless they say otherwise. Line numbers are at 131b1dcb.

## Problems (ordered by harm)

1. **The refusal list is kept in two places, and one of them is a central list of every model's error types.**
   `Sources/UpMusicData/ModelRead.swift:9-12` (ModelRead passes on `CancellationError` and `LyricsReadError`) and
   `ModelRead.swift:30-37` (ModelCommand passes on `CancellationError`, `LibraryError`, `SchemaError`, `PlaylistError`,
   `SmartCollectionError`, `UserDataError`, `SmartRule.Problem`, `BackupRefusal`, `RestoreRefusal`). Both wrappers
   decide "refusal or storage failure", but each keeps its own list. A new refusal type has to be added to the list in a
   file that has nothing to do with the model. If someone forgets, the refusal is silently reported as a "Database error",
   and the compiler does not catch it. The lists already differ: `LyricsReadError` is a refusal for reads but would be
   reported by a command.
   Better shape: a marker protocol (for example `ModelRefusal: Error`) that each refusal type adopts where it is declared.
   Then one `isRefusal(error)` check, used by both wrappers, replaces both lists.

2. **Two wrappers do the same job, so models build a `ModelRead` from the command wrapper's field.**
   `ModelRead.swift:3-17` and `:19-39` are the same do/catch/send logic. Only the error list (see 1) and the `throw` form
   differ. Because the models keep only a `ModelCommand`, their read methods build a new `ModelRead` on each call from the
   command's `errors`: `Sources/UpMusicData/Libraries.swift:50`, `:139` and `Ratings.swift:64`
   (`ModelRead(errors: command.errors)`). `Schemas` does the same job a third way. It keeps both `errors` (`Schemas.swift:11`,
   `:22`) and a `command` built from it (`:8`, `:18`), and builds its read with `ModelRead(errors: errors)` (`:47`). Every
   other read model keeps a `ModelRead` field (for example `MusicSearch.swift:22`, `Problems.swift:18`).
   Better shape: one wrapper over `DatabaseErrors` with `read`/`command` entry points, or at least one stored field per
   model (`read` and `command` both built once in `init`). Do not reach into `command.errors`.

3. **PlaylistCommands repeats, four times inline, the `save` helper that sits next to it.**
   `Sources/UpMusicData/PlaylistCommands.swift:28-30` (rename), `:38-40` (delete), `:72-74` (remove) and `:91-93` (move).
   Each one does "rows from messages → `command.run { storage write(rows) }` → `saving.finish` → throw `PlaylistError.gone`".
   That is exactly `PlaylistChanges.swift:62-68` `save(_:_:)`, which is `private` to that file. `PlaylistChanges.swift:38`
   even uses `save` for the same `setName` call that `rename` writes out inline. The task made the copies longer by
   splitting each one into `rows`/`result`/`guard`. Today a change to how a write is reported has to be made in five places.
   Better shape: make `save` file-internal in `PlaylistCommands`. Then `rename`/`delete`/`remove`/`move` become
   `try await save(messages) { rows in try await storage.X(..., messages: rows) }`.

4. **The same `save`/`insert` pair is copied between playlist and smart commands.**
   `PlaylistChanges.swift:62-68` and `SmartCollectionCommands.swift:140-146` are the same function except for the thrown
   error (`PlaylistError.gone` / `SmartCollectionError.gone`). The task edited both the same way.
   `PlaylistCommands.swift:97-105` and `SmartCollectionCommands.swift:130-138` `insert` are the same "insert collection →
   finish → throw `libraryNotFound`" with a different kind/rule/entries. Better shape: put one `save(messages, gone:, body)`
   and one `insert(NewCollection)` on `CollectionsSaving`, or on a shared helper that holds `storage`, `command` and
   `saving`. Both command structs already get all three.

5. **SmartResults builds two `SmartResultsHandling` objects that differ only in their storage, and the names do not say which is which.**
   `Sources/UpMusicData/SmartResults.swift:27-29` (`background` and `handling`), with the decorator `SmartCommandStorage` at
   `:50-61`. Nothing says that `handling` is "commands only, reporting" and `background` is "loop and minute check, not
   reporting through the command wrapper". A later edit that passes `handling` to the loop would report failures twice.
   This is also the only model that wraps by swapping in a storage decorator; all the others wrap at the call. Better
   shape: name them by role (`commandHandling` / `backgroundHandling`) and add a one-line comment saying why there are two.
   Reason to keep the decorator: `SmartResultsHandling` is shared code, and wrapping inside it would change the background
   paths, which the task forbids (Work step 3).

6. **The test fake stores a write failure among the reads, and it covers only one write.**
   `Tests/UpMusicDataTests/CollectionsFakes.swift:26`, `:91-92`. `renameFailure` is a field of `CollectionsReads`, but it
   makes the `setName` write fail, and only that write. The fake already has a write-outcome switch (`FakeWriteOutcome`,
   `:21-23`, `answerWrites`, `:62`). Better shape: add a failure case to the write outcome (or a `writeFailure` on `State`)
   that every write method checks, so any collections write can be failed the same way.

7. **RatingsTests repeats `expectCommandFailure` inline three times.**
   `Tests/UpMusicDataTests/RatingsTests.swift:183-195`: three copies of "expect `LibraryDatabaseError`, compare `message`
   with `String(describing: Rejected())`, expect one `.database` value via `reportedErrors`". That is
   `ErrorStreamTestSupport.swift:24-32` `expectCommandFailure`, which this task added and uses everywhere else. Better
   shape: three `await expectCommandFailure(Rejected(), in: fixture.errors) { ... }` calls.

8. **The new `testDatabaseErrors()` helper exists next to about 20 hand-written copies of the same value, and its name clashes with an existing helper.**
   `ErrorStreamTestSupport.swift:15-17` adds `testDatabaseErrors()`. These files still write
   `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))` by hand: `FileWritesFakes.swift:231` (the
   `WritesHarness` this task's L1 test uses), `LoopSetup.swift:19`, `LoudnessTests.swift:20`, `LibrarySummariesTests.swift:217`,
   `ListenSendingFakes.swift:248`, `ModelReadTests.swift:7` and others.
   The new `reportedErrors(_:from:)` (`ErrorStreamTestSupport.swift:19-22`, "send a marker, collect everything before it")
   also repeats `LoudnessTests.swift:61-64` `reportedErrors()` (same name, same marker method, returns a count) and the
   sentinel loop in `PlaysFakes.swift:180-181`. Better shape: switch those places to the shared helpers, or at least
   `LoudnessTests.reportedErrors` and `WritesHarness.errors`, so there is one way to build a test channel and to drain it.

9. **The L1 test copies the assembly's wiring closure.**
   `Tests/UpMusicDataTests/RatingsTests.swift:271-274` writes out `{ try await fileWrites.queue($0, target: $1, tracks: $2).value }`
   and `wakeFileWrites: fileWrites.wake` again from `Sources/UpMusicData/DataLayerWritingModels.swift:115-116`. The test is
   meant to check "as the assembly wires them". If the assembly's wiring changes, the test keeps passing on the old wiring.
   Better shape: a small internal factory (for example `Ratings(storage:errors:changes:queue:fileWrites:)`, or a static
   that builds the two closures from a `FileWrites`) used by both the assembly and the test.

10. **The collections failure test builds the same setup twice.**
    `Tests/UpMusicDataTests/CommandFailureTests.swift:38-48`: `PlaylistModelSetup()` plus
    `prepare { $0.renameFailure = FakeStorageError() }` is repeated for `setup` and `undo`. Better shape: split it into two
    tests (playlist command, apply-change command), or use a parameterized test over the two commands with one setup line.

11. **Two `run` overloads repeat the do/catch, and the sync overload has one caller.**
    `ModelRead.swift:22-28`. The sync overload is used only at `Backup.swift:51`. It also drops the `Sendable` constraint
    that the async one has. This is small, but it is another copy of the wrapper body. Better shape: keep it, but have both
    overloads call the shared `failure`/`isRefusal` from item 1. That is already true for `failure`, so the cost is low;
    note it if item 1 is reworked. Reason to keep: `storage.copy` is synchronous.

12. **The new architecture rule is placed out of order.**
    `docs/architecture.md:42-43` puts rule 25 before rule 24 (`:44`). The section already has rule 23 after rule 9, so
    this follows an existing pattern. Still, the task asked for it to be "placed with the data rules", and putting 25 after
    24 would keep the numbers in order without changing anything else.

## Files read in full / searched / not covered

Read in full at 131b1dcb: ModelRead.swift, DatabaseErrors.swift, PlaylistChanges.swift, SmartCollectionCommands.swift,
PlaylistCommands.swift (lines 1-130), CommandFailureTests.swift, ErrorStreamTestSupport.swift. Read the whole diff of every
other touched file (AppStateModel, Backup, Collections, DataLayerAssembly, DataLayerWritingModels, FileWrites, Libraries,
Ratings, Schemas (lines 1-50 in full), SmartResults (lines 1-80), architecture.md data section, and every test file in the
diff). The task file was read.

Searched for: other `DatabaseErrors(databaseURL:` constructions; `ModelRead(` uses; `ModelCommand`/`command.run` uses;
`errorsBefore` and marker/sentinel drains (`CocoaError(.fileReadUnknown)`, `Marker`, `EndOfErrors`); the collections fake's
failure mechanisms; the assembly's `queueFileValues` wiring.

Not covered: the rest of Libraries.swift, Ratings.swift, Backup.swift, FileWrites.swift and the SmartResults handling code
beyond the diff hunks; the untouched parts of the test files (RatingsTests, BackupTests, CollectionsSmartTests,
SmartResultsTests); whether other modules (Shell) repeat the `LocalizedError` mapping.
