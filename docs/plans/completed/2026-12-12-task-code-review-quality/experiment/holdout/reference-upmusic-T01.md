# Reference list: upmusic T01 (a2ddc18b..131b1dcb)

Merged from audit-upmusic-T01-1.md (A1) and audit-upmusic-T01-2.md (A2), each item checked against 131b1dcb.
Paths: S = `Packages/UpMusicData/Sources/UpMusicData/`, T = `Packages/UpMusicData/Tests/UpMusicDataTests/`.

## Kept

### Production code

- **R1.** S/ModelRead.swift:3-17 vs :19-39. `ModelCommand` repeats `ModelRead` (catch, pass cancellation and refusals through, else `errors.send`) in a different style and with a different refusal list. Harm: high. Source: both. Prescribed by task (a separate command wrapper "next to `ModelRead`").
- **R2.** S/ModelRead.swift:32-33. Pass-through cases that cannot happen: no wrapped call throws `LibraryError`, `SchemaError`, `PlaylistError`, `SmartCollectionError`, `BackupRefusal` (UpMusicData types, thrown around the wrapper), `UserDataError` (only `PlaysStorage`, not wrapped), `RestoreRefusal` (restore, not wrapped) or `SmartRule.Problem`. Harm: medium. Source: both.
- **R3.** S/ModelRead.swift:1, :30-38. The generic wrapper names every model's refusal type, and imports `UpMusicDataStorage` only for that; each new refusal type must be added here or it is reported as a database failure. Harm: medium. Source: A2 (A1 mentions it only as the harm of R2).
- **R4.** S/ModelRead.swift:22-28; S/Backup.swift:51. Sync and async `run` overloads with the same body and different `Sendable` constraints; the sync one exists only for `Backup`. Harm: low. Source: both.
- **R5.** S/ModelRead.swift. File name hides the second type `ModelCommand`. Harm: low. Source: both.
- **R6.** S/Libraries.swift:50, :139; S/Ratings.swift:64; S/Schemas.swift:47. Reads build `ModelRead(errors: command.errors)` per call (Schemas uses `errors`), while sibling models store one `ModelRead` field (e.g. MusicSearch.swift:16, Problems.swift:11). Harm: medium. Source: both.
- **R7.** S/Schemas.swift:8, :11, :18, :22. `Schemas` stores both `errors` and `command`, which holds the same `errors`. Harm: low. Source: both.
- **R8.** S/AppStateModel.swift:11-12; S/Libraries.swift:7, :12; S/Ratings.swift:21-22; S/Schemas.swift:8, :13; S/FileWrites.swift:34, :37. Fields `command` (error wrapper) and `commands` (`CommandQueue`) sit side by side, differ by one letter, mean unrelated things. Harm: medium. Source: A1.
- **R9.** About 50 `command.run { try await storage.… }` sites in S/Libraries.swift, Schemas.swift, Ratings.swift, PlaylistCommands.swift, PlaylistChanges.swift, SmartCollectionCommands.swift, FileWrites.swift:68, AppStateModel.swift:32, Backup.swift:51 vs the storage decorator in S/SmartResults.swift:50-61. One rule applied two ways; a new storage call left unwrapped goes unreported. Harm: medium. Source: both.
- **R10.** S/SmartResults.swift:27-33. Two `SmartResultsHandling` values built from the same inputs, differing only in storage; names `background`/`handling`/`wrapped` do not say which one reports. Harm: medium. Source: both.
- **R11.** S/PlaylistCommands.swift:28-30, :38-40, :72-74, :91-93 vs S/PlaylistChanges.swift:63-69. rename/delete/remove/move each hand-write rows + wrapped write + `finish` else `PlaylistError.gone`, which is the type's own private `save(_:_:)`; the change made each copy longer. Harm: medium. Source: both. Pre-existing; prescribed by task ("keep each command's structure").
- **R12.** S/PlaylistChanges.swift:63-69 vs S/SmartCollectionCommands.swift:140-146. Two `save` functions identical apart from the thrown "gone" error; both edited the same way here. Harm: medium. Source: both. Pre-existing.
- **R13.** S/PlaylistCommands.swift:97-105 vs S/SmartCollectionCommands.swift:130-138. Same wrapped `insertCollection` + `finish(.added)` + `libraryNotFound` sequence in both `insert`s. Harm: low. Source: both. Pre-existing.
- **R14.** S/Schemas.swift:53-54, :67-68, :81, :93-94, :107. "Wrapped read of all schemas, pick by id, compile" written five times. Harm: medium. Source: both. Pre-existing; prescribed by task (keep structure).
- **R15.** S/Schemas.swift:58-59, :73-74, :85-86, :98-99, :112-113; :96, :110. `changes.send(.schemaChanged)` + `queue.wake` five times, `schemaChanged + fieldsChanged` rows twice. Harm: low. Source: A2. Pre-existing.
- **R16.** S/Schemas.swift:53, :67 vs :83, :96, :110. `rows` means schema records in some commands and message rows in others. Harm: low. Source: A2. Pre-existing.
- **R17.** S/Ratings.swift:40-50 vs :53-61. `setRating` and `setLove` are the same flow (wrapped mode read, files branch, rows, wrapped save, `finish`); the change added the same mode read to both. Harm: low. Source: both. Partly pre-existing.
- **R18.** S/Ratings.swift:46, :57, :70. `MessageQueue.rows(for: UserDataChanged())` built three times. Harm: low. Source: both. Pre-existing.
- **R19.** S/Libraries.swift:98, :116, :153. Wrapped `folderRoot(id:)` + `folderNotFound` guard written three times. Harm: low. Source: both. Pre-existing.
- **R20.** S/PlaylistCommands.swift:16; S/PlaylistChanges.swift:12 vs S/SmartCollectionCommands.swift:155-158. "Collections of library, else `libraryNotFound`" hand-written twice next to an existing helper `collections(of:missing:)`. Harm: low. Source: both. Pre-existing.
- **R21.** S/Libraries.swift:170-171. `messages:` continuation kept its old column after the call moved into a closure. Harm: low. Source: both.

### Tests

- **R22.** T/RatingsTests.swift:184-195. Three hand-written "expect `LibraryDatabaseError`, check message, check `reportedErrors`" blocks, which is `expectCommandFailure` (T/ErrorStreamTestSupport.swift:24-32) added in this change. Harm: medium. Source: both.
- **R23.** T/AppStateModelTests.swift:39-43. Hand-rolled copy of `expectCommandFailure` because the text is checked with `contains`. Harm: low. Source: both.
- **R24.** T/ErrorStreamTestSupport.swift:15-17. New `testDatabaseErrors()` while the same `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))` stays inline in ~36 test files, including fixtures touched here (T/SmartResultsTests.swift:8, T/SmartDrawCommandTests.swift:12). Harm: low. Source: both.
- **R25.** T/ErrorStreamTestSupport.swift:19-22 vs T/LoudnessTests.swift:60-63, T/PlaysFakes.swift:180-181, T/DatabaseErrorsTests.swift:117-118. Another "send marker, then `errorsBefore`" helper, with an anonymous `CocoaError(.fileReadUnknown)` marker and a name `reportedErrors` already used with other meanings. Harm: low. Source: both.
- **R26.** T/CollectionsFakes.swift:26, :91-94 vs :21-23, :125-135. Write failure `renameFailure` stored in the reads struct, honored only by `setName`, not recorded, beside the existing `FakeWriteOutcome`/`record` mechanism. Harm: medium. Source: both.
- **R27.** T/CommandFailureTests.swift:8-56. Libraries/Schemas/Collections failure tests and the `LibraryDatabaseError` description test sit in a new cross-model suite, while the same task's tests for Ratings, Backup, SmartResults, AppState, FileWrites went into each model's suite. Harm: medium. Source: both.
- **R28.** T/CommandFailureTests.swift:18-27. `refusalIsThrownAndNotSent` repeats T/LibrariesTests.swift:87-103; its refusal comes from `Libraries.inserted` outside the wrapper (S/Libraries.swift:73, :186-192), so it does not exercise the wrapper's pass-through; the first `addFolder` (:21) is unneeded. Harm: low. Source: A1. Prescribed by task (test and scenario named in the task).
- **R29.** T/CommandFailureTests.swift:18. Model-neutral name for a Libraries-only test in a cross-model suite. Harm: low. Source: A2. Prescribed by task (name given in the task).
- **R30.** S/ModelRead.swift:19-39 vs T/ModelReadTests.swift. `ModelCommand` has no unit test of its own (pass-through, sync overload, success path); covered only indirectly (architecture rule 4). Harm: medium. Source: A1.
- **R31.** T/CommandFailureTests.swift:38-50. Two identical `PlaylistModelSetup` + `renameFailure` blocks differing only in the command. Harm: low. Source: both.
- **R32.** T/RatingsTests.swift:266-278 vs S/DataLayerWritingModels.swift:55-57. Test copies the assembly's `Ratings`→`FileWrites` closure wiring and builds a second `FakeRatingsStorage` outside `RatingsFixture`. Harm: low. Source: both.
- **R33.** T/SmartResultsTests.swift:86-92. `newDraw` failure test placed in SmartResultsTests while `newDraw` tests live in T/SmartDrawCommandTests.swift. Harm: low. Source: A1.
- **R34.** T/SmartResultsTests.swift:77-84. Passes `.renamed, 1`, which are `firstSave`'s defaults (:16-19), and largely repeats the `full` case (:63-66). Harm: low. Source: A1. Test itself prescribed by task.
- **R35.** T/CollectionsSmartTests.swift:156-170. One parameterized test mixes two causes; `answerWrites(.gone)` matters only for `Setup.smart`. Harm: low. Source: A1. Test itself prescribed by task.
- **R36.** T/ModeSwitchStorageTests.swift:14 (pattern at :17, :25, :114, :121, :131, :210-232). Mode asserted as raw integers. Harm: low. Source: both. Pre-existing pattern.
- **R37.** T/RatingsTests.swift:180-203. One test checks failure of three commands, no wakes and recovery. Harm: low. Source: A1. Partly pre-existing.
- **R38.** T/ErrorStreamTestSupport.swift:19-32 with S/DatabaseErrors.swift:42-45. `expectCommandFailure` works only once per `DatabaseErrors`: `subscribe()` replays `latest`, which after one call is the previous marker, so a second call's `errorsBefore` returns `[]` and fails. The precondition is not stated; it is why T/CommandFailureTests.swift:45-49 builds a second `PlaylistModelSetup` and T/RatingsTests.swift:184-195 writes the helper out by hand with one stream. Harm: medium. Source: run F.

## Rejected

- A1#17 (`CollectionsSaving.rows` pass-through, CollectionsMessage.swift:26-28): file not touched by the change.
- A1#32 (BackupTests:15 builds its own `Backup`): the test needs a different storage type (`HeldBackupStorage`); one constructor call is not real duplication.
- A2#15 (`playlist(_:)` vs `smart(_:)`): they differ in return type, rule unwrap and error; a shared helper saves little, taste.
- A2#21 (`errors:` parameter position differs across inits): labeled arguments, order is taste; Schemas/SmartResults/FileWrites positions pre-existing.
- A2#23 (wrapped read nested in an argument, PlaylistCommands:46-53): taste; the same inline style is used at :36 and :68, so "as the other sites do" is wrong.
- A2#5 second part (`SmartCommandStorage.read` wraps the reconciliation body, not just storage): plan conformance, not quality; the body runs inside `storage.read`, so wrapping that call necessarily includes it.
