# Reference: libra T9 (backup from settings), `git diff 89620baa d57d889b`

Paths are relative to `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/` at d57d889b unless noted.
Sources: audit 1 = audit-libra-T9-1.md, audit 2 = audit-libra-T9-2.md (item numbers in brackets).

## Kept

**R1.** WholeAppBackupFromSettingsTest.kt:65-75 vs WholeAppBackupRestoreTest.kt:36-46, 64-66.
The A8 test re-writes the "state A (tab COLLECTIONS) → `backUpDatabase` → state B (tab DRIVES)" setup that `prepareBackupThenLaterState` already does. Harm: medium. Source: both (1#1, 2#3). The task puts A8 in the new suite. It does not rule out sharing the helper.

**R2.** WholeAppBackup.kt:24-27, 37-40.
The wait for a terminal result appears twice. `is Done || is Failed` is spelled out for each task type, and the two copies differ: restore waits for a result unlike the previous one, backup accepts any result. Better: one wait helper. Harm: medium. Source: both (1#5, 1#8; 2#4, 2#5). The "new result" rule for restore is prescribed by the task.

**R3.** WholeAppBackup.kt:28, 41.
The state is read again after the wait. `checkNotNull(maintenance.restoreTask.value)` cannot fail because the wait already proved the value is not null. Better: the wait returns the value it saw. Harm: low. Source: both (1#6, 1#7; 2#4).

**R4.** WholeAppBackupFromSettingsTest.kt:48-50.
The test rebuilds the covers folder (`documentsDirectoryPath / "covers"`, a copy of `BookCoverStorage.kt:13` in commonMain) and takes `.single()` of a directory listing. The opened `BookCard` already has `coverPath`, and sibling tests use it (WholeAppCloudDisconnectTest.kt:43, WholeAppCloudConnectTest.kt:61). Harm: medium. Source: both (1#3; 2#2 cover-folder part, 2#17).

**R5.** WholeAppBackup.kt:14-19, 30, 35; WholeApp.kt:41.
`WholeAppBackup` takes the whole `WholeAppFakes` but uses only `time`, `copiedArchive` and `pickedBookFiles`. Siblings take only the parts they need: `holder, time, database`, or `fakes.cloudKit, fakes.pushHandlers`. Harm: low. Source: both (1#10, 2#6).

**R6.** WholeAppFakes.kt:74, 83-84, 150, 226-238; WholeAppBackup.kt:30.
A mode flag and a nullable collaborator. `copySharedFilesTo: Path?` creates an optional `ArchiveCopyingShare`, and `RecordingShare` branches on it (`?: true`). `backup.create()` fails at run time if the test did not set the flag. Harm: medium. Source: both (1#11, 2#1). Prescribed by task: copying is switched on at one point in `WholeAppFakes` and is off by default.

**R7.** WholeAppFakes.kt:74, 84, 211.
Misleading names. The fake copies every shared file, book shares included, but `copiedArchive` and `ArchiveCopyingShare` say "archive". The constructor parameter `copySharedFilesTo` calls the same thing "shared files". Harm: low. Source: both (1#13, 2#8). The class name `ArchiveCopyingShare` is prescribed by task. `copiedArchive` is not.

**R8.** WholeAppBackup.kt:22-31, 33-42 vs WholeAppReader.kt:96-101 (and `runAction` in WholeAppAction.kt:5-10).
The waits and result checks run inside `time.runAction`, so the action is logged only after the wait. The sibling `openChapterByIndex` keeps only the trigger in `runAction` and waits after it. Harm: low. Source: audit 2 (2#12).

**R9.** AppStatePreparation.kt:113-125 vs WholeAppDatabase.kt:20-30.
"Open a driver by database name, run a block, close" is written twice. The new `name` parameter now differs between the two copies. Harm: low. Source: audit 1 (1#20). Pre-existing.

**R10.** WholeAppBackupFromSettingsTest.kt:46, 56.
The rating literal `4` is written in the action and again in the assertion. Harm: low. Source: both (1#23, 2#16).

**R11.** WholeAppBackupFromSettingsTest.kt:71 vs :40.
`StoredReadingPlace(ReflowableTextAnchor(0, 120), 0.02f, time.startEpochMillis)` passes unexplained numbers by position. Line 40 in the same file names its arguments. Harm: low. Source: both (1#24 line-71 part, 2#15).

**R12.** WholeAppBackupRestoreTest.kt:48-62 vs WholeAppTestSupport.kt:19-22, 65-66.
`newTime()` and `START_EPOCH_MILLIS` repeat `createTime()` and its epoch literal. `start()` repeats `startApp` and then advances time. The new backup suite uses the shared helpers, so the two backup suites now do this differently. Harm: low. Source: both (1#27, 2#21). Pre-existing.

**R13.** WholeAppBackupFromSettingsTest.kt:83, 88; AppStatePreparation.kt:43, 89.
The running app's pending restore is observed through `AppStatePreparation`, whose documented role is "State the app finds at start, written before the graph exists". Harm: low. Source: audit 2 (2#19). Prescribed by task: it lists `hasPendingRestore` (R2) as an input of A8.

## Rejected

- Archive entry names `"libra.sqlite"` and `"covers/$name"` in WholeAppBackup.kt:46, 50 (1#4, 2#2 archive part): these are the test's expected archive format, which the task states. Each appears once in the test layer. Reusing the private production constants would make the check circular.
- One-line `pickedBookFiles = listOf(ImportedLocalBookFile(...))` in WholeAppBackup.kt:35 and WholeAppDeviceLibraryTest.kt:84 (1#2, 2#7): two one-line uses of a public fake property, with no shared rule that could drift.
- `copiedArchive` as a second channel or a forwarding API (1#12, 2#9): the state lives only in `ArchiveCopyingShare.copied`. `create()` reads it and returns it, and the task prescribes both "the fake gives the path of the last copy" and "create returns the copy".
- `ArchiveCopyingShare.shareText` returns `false` while `RecordingShare` returns `true` (1#14, 2#10): the wrapped `shareText` is never called. The class has to be a `SystemShare` because `backUpDatabase` (AppStatePreparation.kt:65-69) passes it to `DatabaseBackupManager`, and the task prescribes one shared class.
- `SystemCallLog` KDoc removed (1#15): the comment became false once the share could copy, and CLAUDE.md sets "no comment" as the default.
- "a test replaces any part with `copy`" called misleading (1#16): the claim is false. `copy` refers to the `ExternalParts` data class, which `WholeApp(fakes, external = ...)` accepts (WholeApp.kt:21).
- `database(archive)` name and the `"whole-app-backup.db"` file name (1#17, 2#11 name part): taste. The name is a named local used once, and the task prescribes a separate name under `getDatabaseFilePath`.
- `java.io.File` mixed with okio (1#18, 2#11 I/O part): the layer already mixes them (WholeAppDeviceLibraryTest.kt:81-83, WholeAppCloudDisconnectTest.kt:43), and `ZipFile` needs a `File` anyway.
- Database file location handled in two places (1#19): both are one-line calls to `getDatabaseFilePath`, the platform owner of that location, so no rule is repeated. The shape is prescribed by task.
- `backUpDatabase` and `create()` as parallel sequences (1#21): they are two different entry points (the manager directly vs the controller). The shared tail is two checks on different result types.
- Invalid file and share copies placed in `preparation.backupFolder` (1#22, 2#18): the folder's documented role is files saved outside the app, and both uses fit it. A7 also uses the preparation for `prepareDeviceBook`, not only for the folder.
- Other magic values in 1#24 (`characterOffset = 10`, `"invalid.zip"`, `"not a backup"`): the first is already a named argument, and the strings explain themselves.
- Precondition `assertEquals(DRIVES, current.session.selectedTab)` at WholeAppBackupFromSettingsTest.kt:80 (1#25, 2#14): it is a guard that the `current` comparisons later in the test tell state B from state A. It is not a check of the test's own write.
- Repeated "settings + reading place still B" pair at :84-85, :89-90 (1#26, 2#13): two lines repeated once, matching the two steps of the spec. The two lines cover different stores, so they are not redundant. Extracting them is taste.
- `prepareBackupThenLaterState` and `LATER_TAB` left with one caller (1#28, 2#22): a named private helper with one caller is fine, and its comment still describes the remaining test. The real problem is R1.
- `database: WholeAppDatabase = this.database` shadowing a property (1#29): the convention is already in place across the layer (WholeAppUserData.kt:40-93, WholeAppSettings.kt:40-52), and the task prescribes reads "with a database parameter". Renaming is taste.
- `DEFAULT_DATABASE_NAME` repeated in AppStatePreparation.kt (1#30): it is already a named constant, so repeating it is not a magic value.
- Stores constructed repeatedly in `PreparationStores` (1#31): the `LibraryStore` instances take different clocks, and the other stores are built once per function.
- `result != previous` with `RestoreTask.Done` being a `data object` (1#9): a latent behavior problem, not code quality. The rule is prescribed by task.
- `bookIdOf(file).also { recordReadingPlace(it, place) }` (2#20): ordinary Kotlin that reads clearly.
