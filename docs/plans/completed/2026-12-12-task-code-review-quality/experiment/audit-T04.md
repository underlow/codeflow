Audit of `git diff 60681956 ddd1357c` in /Users/underlow/Projects/upmusic (T04). All paths are under Packages/UpMusicData/ unless noted, and all line numbers are at ddd1357c. I did not build or run anything.

1. Sources/UpMusicData/Loudness.swift:79-81 and :83-85. **Inconsistent with sibling code.** `progress()` builds `ModelRead(errors:)` and `changes()` builds `ChangeSignals(changes:)` again on every call. Every sibling model builds these once in init and stores them as `read`/`signal` (LibrarySummaries.swift:14,21-22, FilesRootSummaries:20, Ratings:32, Schemas:19, Problems:18, …). **Better:** stored `private let read: ModelRead` and `private let signal: ChangeSignals`, as in LibrarySummaries. Harm: medium.

2. Loudness.swift:41, :53-55, :64. **Misleading rename.** The stored `changes: DataChanges` was renamed `channel` only to free the name for the new `changes()` method. Siblings keep the input as `changes` and store `signal`. The private `State.changes` counter at :31 (pre-existing) is also not a change list; it is a generation counter. **Better:** store `signal` (item 1), which removes the clash; rename the counter, e.g. `generation`. Harm: low.

3. Loudness.swift:87-92. **Inconsistent with sibling code / hides future cases.** `selects` uses `default: false`. Every sibling `selects` lists every `DataChange` case, so a new case forces a decision (LibrarySummaries.swift:63-70, PlaysHistory.swift:27-33, FilesRootSummaries.swift:43-50). **Better:** an exhaustive switch. Harm: medium.

4. Loudness.swift:64-66 and :89. **Rule in two places.** The worker inbox predicate (`if case .libraryFiles(.filesChanged)`) and the reader's `selects` each check `.libraryFiles(.filesChanged)` separately. **Better:** one named predicate both use, or a note on why they differ. Harm: low.

5. Tests/UpMusicDataTests/LoudnessTests.swift:101-106. **Test inconsistent with siblings.** `loudnessIgnoresOtherChanges` has 4 hand-written `#expect`s and covers no positive `selects` case. Sibling suites use parameterized `@Test(arguments:)` over `selects` (FilesRootSummariesTests.swift:53-66, LibrarySummariesTests.swift:165-177). **Better:** two parameterized tests, one for selected cases and one for ignored ones. Harm: low.

6. Tests/UpMusicDataTests/LoudnessTests.swift:91-99. **Test quality.** `loudnessSignalsOnLoudnessAndFilesChanged` only asserts `next() != nil`. If a change is wrongly ignored, the test does not fail; it hangs until the 1-minute suite time limit. Sibling tests share the pattern. **Better:** check the selection through `selects` arguments (item 5) and keep one signal smoke test. Harm: low.

7. Sources/UpMusicData/Collections.swift:51-55 and :90-94. **Inconsistent attribute (`@discardableResult` moved by the edit).**
   - The new methods were inserted below the existing `@discardableResult`, so the attribute now sits on `undo` only.
   - `redo` and `applyPlaylistChange` / `applySmartCollectionChange` lost it.
   - In SmartResults.swift:45-47, neither `undo` nor `redo` has it.

   Every other command in `Collections` has it. **Better:** the attribute on all four `undo`/`redo` methods in both files and back on the `apply…` methods, or on none consistently. Harm: medium.

8. Collections.swift:57, :96 and SmartResults.swift:49. **Two entry points; code kept for tests.** In production, `applyPlaylistChange`, `applySmartCollectionChange` and `applyDrawChange` are now reached only through the one-line `undo`/`redo` wrappers. About 50 test calls still use them directly, often as `apply…(edit.undo)` / `apply…(edit.redo)`, which duplicates the new public API:
   - CollectionsPlaylistTests.swift:68-69, 142-143
   - CollectionsPlaylistChangeTests.swift:37-38, 50-52, 157-159
   - CollectionsSmartTests.swift:20-21, 36-45, 96-99, 220-222
   - SmartDrawCommandTests.swift:50-88, 173-178

   This conflicts with architecture rule 4 ("nothing is added that only tests use"). **Better:** tests that hold an edit call `undo`/`redo`; keep `apply…` private or limit it to the raw-change tests. Harm: medium.

9. Tests/UpMusicDataTests/CollectionsPlaylistChangeTests.swift:12-24. **Test overlaps existing tests and repeats a literal.**
   - The new `undoAndRedoApplyTheEditsChanges` checks what the existing apply(edit.undo/redo) tests check, only through the new wrappers.
   - It repeats `CollectionRow(library: Setup.library, kind: .playlist, name: …, rule: nil)` twice. That literal already appears in CollectionsPlaylistSupport.swift:21 and 3 more test sites, and no helper exists, unlike `Setup.smartRow()` for smart rows.

   **Better:** add a `Setup.playlistRow(name:)` helper, and move the existing edit-based tests onto `undo`/`redo` rather than adding a parallel test. Harm: low.

10. Undo value types:
    - PlaylistTypes.swift:47-50, SmartCollectionTypes.swift:13-16, SmartResults.swift:14-17: three identical `{ let undo: X; let redo: X }` structs.
    - Collections.swift:52-55, 91-94 and SmartResults.swift:45-47: six identical one-line wrappers.
    - SmartDrawEdit lives in the model file, while the other two live in *Types files.

    **Category:** duplicated shape, pre-existing for the structs; the wrappers are new. **Better:** one generic `Edit<Change>` (or a protocol), with the types placed consistently. Harm: low.

11. Sources/UpMusicData/PlaylistCommands.swift:5-6. **Wrong owner / widened visibility.** The whole implementation struct (internal storage, command, saving, fileSystem) is made `public` only to expose one constant. The module already has a precedent for public limits: the free constant `public let queueRowLimit = 1_000_000` in Sources/UpMusicDataTypes/SavedQueue.swift:4. The old shell read the limit as `database.playlistEntryLimit` (UpMusicShell/Sources/UpMusicShell/PlaylistEditor.swift:173). **Better:** `public let playlistEntryLimit` in UpMusicDataTypes, or a static on `Collections`, with `PlaylistCommands` kept internal. Harm: medium.

12. Sources/UpMusicData/LyricsOperations.swift:24 and :92. **Same pattern.** The whole `LyricsOperations` struct (private client, store, reading, files) is made public just to reach the static `refusingSource`. **Better:** a static on `LyricsStorageChoice` or `LyricsModel`, or a free function, with `LyricsOperations` kept internal. Harm: medium.

13. Sources/UpMusicData/MovePlanner.swift:23. **Widened implementation type used only as a namespace.** The planner struct becomes `public` only so that `MovePlanner.Paths`, `Refusal`, `FileRefusal`, `GroupRefusal` and `LibraryMarks` can be named. The nesting is pre-existing. **Better:** move these value types to top level (or a `Move…` namespace enum) and keep the planner internal. Harm: low.

14. Sources/UpMusicDataTypes/SmartRule.swift:13-16 and :174-186 versus Sources/UpMusicData/TrackQuery.swift:3-6 and QueryResolution.swift:49-55. **Duplicated public type and logic (pre-existing; this change makes it more visible).**
    - `SmartRule.Field { builtIn(key:), user(name:) }` and `FieldReference { builtIn(key:), user(name:) }` are identical enums.
    - Both resolve through the same switch over `SchemaField.builtIn` / `.user(named:)`.
    - Both are now public, so the shell sees two types for one concept.

    **Better:** one `FieldReference` in UpMusicDataTypes, used by `SmartRule` (with `resolve` throwing on top of it). Harm: medium.

15. Sources/UpMusicDataTypes/UserDataMode.swift:9-27. **Wrong file / inconsistent placement.** Three moved types were appended to UserDataMode.swift:
    - `UserDataTransfer` and `UserDataModePreview`, from the task;
    - `UserDataError` (invalidRating, playNotFound), which is unrelated to the mode and not named in D5.

    Meanwhile `LoudnessProgress` got its own file, Sources/UpMusicDataTypes/LoudnessProgress.swift. **Better:** a file per type, or at least UserDataError in its own file. Harm: low.

16. MoveRequest.swift:10-18 and Loudness.swift:142-147. **Near-duplicate flags in one module.**
    - `MoveRequest.StopFlag` (OSAllocatedUnfairLock; `stop` / `isStopped`) and `CancelFlag` (Atomic; `set` / `isSet`) do the same job with different primitives. This is pre-existing.
    - This change also needlessly rewrote StopFlag's property initializer into `init()`; `public init() {}` was enough.

    **Better:** one public flag type, used by both. Harm: low.

17. MoveRequest.swift:51-53. **Visibility widened without a caller.** `requiresLibraryTracks` and `recording` became public getters, but the shell's move code at ddd1357c reads `request.pairs`, `request.stop` and `request.removeEmptyParents`, not these. The task says "do not open anything the shell does not call". `pairs` is public while `Pair`'s members stay internal, so outside code can only count it. **Better:** keep these two internal. Harm: low.

18. LibrariesTypes.swift:33 (`LibraryError`) and RestoreApply.swift:10 (`PendingRestoreFailure`). **Inconsistent with sibling public errors.** Both are now public without `Sendable`. The sibling errors made public here declare it: `PlaylistError`, `SchemaError`, `SmartCollectionError`, `UserDataError`, `TemplateValidationError`. The old package's `LibraryError` also has it. **Better:** add `Sendable`. Harm: low.

19. SchemaValidation.swift:4-21. **Inconsistent mutability (pre-existing).** In `FieldInput`, `name` is `let` while the other stored properties are `var`. It is now public, with a public initializer that repeats the defaults that used to be on the properties. **Better:** all `let` with the defaults only in the initializer, which is how the new code already does it. Harm: low.

20. SchemaValidation.swift:23 versus UpMusicShell/Sources/UpMusicShell/TagEditorModel.swift:185. **Name clash once the shell imports UpMusicData.** The top-level public `FieldEdit` (a schema field edit) and the shell's nested `TagEditorModel.FieldEdit` (a tag edit) share a name. Inside TagEditorModel the nested one shadows the layer type. **Better:** a more specific layer name, e.g. `SchemaFieldEdit`. Harm: low.

21. Magic values, pre-existing in moved code:
    - SmartRule.swift:85: the "64 KB" text repeats `maximumBytes`.
    - SmartRule.swift:152 and Ratings.swift:44: the star range `1...5` is duplicated.
    - SmartRule.swift:153, 158: string keys `"rating"`, `"lastPlayed"`, `"dateAdded"`.

    **Better:** one shared star-range constant, and the message built from `maximumBytes`. Harm: low.

22. TemplateModel.swift:26-35. **Partially opened type.** `field`, `position` and `message` are public, but `kind` and `cycleFields` stay internal. The shell can show the message but cannot branch on the error kind. This is fine if intended; flagged because the surface is asymmetric. Harm: low.

23. LyricsTrack.swift:39. **A general-purpose helper on an unrelated type (pre-existing, now public).** `LyricsTrack.text(_:)` is a "join strings with comma and trim" helper; the shell calls it as `LyricsTrack.text(track.artists)`. **Better:** computed `artistText` / `titleText` / `albumText` on `LyricsTrack`. Harm: low.

24. Old package UpMusicLibrary, kept until removal. These copies exist with the same public names. The SmartRule copy differs only by visibility and minor shape: about 240 diff lines after stripping access modifiers.
    - Copies of the moved types:
      - `SmartRule`: UpMusicLibrary/Sources/UpMusicLibrary/SmartRule.swift:18
      - `UserDataTransfer` and `UserDataModePreview`: UserDataMode.swift:46, :58
      - `LoudnessProgress`: LoudnessWorker.swift:20
      - `UserDataError`: UserData.swift:20
      - `UserDataMode.usesFiles`: UserDataMode.swift:13
    - Newly public layer types that also exist in the old package:
      - `LibraryError`: LibraryModel.swift:63
      - `SchemaError`: SchemaOperations.swift:5
      - `TemplateValidationError`: TemplateModel.swift:26
      - `PlaylistEdit`, `PlaylistCreation`, `PlaylistAddition`, `PlaylistError`: Playlists.swift:59, 64, 70, 77
      - `PlaylistImport`: PlaylistImport.swift:12
      - `SmartCollectionEdit`, `SmartCollectionCreation`, `SmartCollectionError`: SmartCollections.swift:65, 70, 75
      - `LyricsTrack`: FetchedLyrics.swift:28
      - `PlaylistFile`: PlaylistFile.swift:37

    Any file that imports both modules gets ambiguous names. Within UpMusicData, no copy remains: the storage `SmartRule`, `LoudnessProgress`, `UserDataTransfer`, `UserDataModePreview` and `UserDataError` were removed cleanly. Harm: medium (temporary).

Most important:
- **#11/#12:** `PlaylistCommands` and `LyricsOperations` are made public whole just to expose one constant and one static. The module's own precedent is the free constant `queueRowLimit` in UpMusicDataTypes.
- **#1/#3:** `Loudness` departs from the sibling reader pattern. It builds `ModelRead` and `ChangeSignals` per call (and renamed its stored channel to avoid a clash), and its `selects` uses `default:` instead of an exhaustive switch.
- **#8 (with #7):** `undo`/`redo` were added as one-line wrappers while `apply…Change` stays the internal entry point that about 50 tests call with `edit.undo`/`edit.redo`. There are two ways to do one thing, and `@discardableResult` is now misplaced across the new methods.
