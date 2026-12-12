# Review: libra task 9 (backup from settings), 89620baa..d57d889b

Paths are under `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/` unless given in full.

## Problems

1. **The "back up state A, then write state B" setup now exists three times.**
   `WholeAppBackupFromSettingsTest.kt:67-76`, `WholeAppBackupRestoreTest.kt:36-46` (`prepareBackupThenLaterState`),
   `WholeAppRemotePushTest.kt:64-67`. Each one saves a session with tab COLLECTIONS, calls `backUpDatabase()` and
   saves DRIVES. The two older files each declare their own `BACKED_UP_TAB`/`LATER_TAB` (`WholeAppBackupRestoreTest.kt:64-66`,
   `WholeAppRemotePushTest.kt:95-97`). The new test writes `AppTab.COLLECTIONS`/`AppTab.DRIVES` inline, so a reader cannot
   tell which tab is A and which is B. Better: one `AppStatePreparation` helper (for example
   `backUpThenChangeTab(): Path`) with the two tab constants defined once, called from all three tests.

2. **`WholeAppBackupRestoreTest` keeps its own copies of shared test helpers.** This file is touched by the change.
   `newTime()` (`WholeAppBackupRestoreTest.kt:48`) and `START_EPOCH_MILLIS` (`:59`) repeat `createTime()`
   (`WholeAppTestSupport.kt:65-66`), and the same epoch literal appears in 7 other whole-app test files.
   `start()` (`:50-55`) overlaps `startApp` (`WholeAppTestSupport.kt:19-22`). Only one test is left, so
   `prepareBackupThenLaterState` now has a single caller. Better: use `createTime()`/`startApp`, and fold the A/B setup
   into the shared helper from item 1.

3. **The share copy mode has three names, and one of them is wrong.** The parameter is `copySharedFilesTo`
   (`WholeAppFakes.kt:74`), the field is `archiveShare` (`:83`), the result is `copiedArchive` (`:84`), and the class is
   `ArchiveCopyingShare` (`:211`). When the mode is on, `RecordingShare` copies every `shareFile` call (`:235-238`),
   including book-file shares such as `.fb2.zip`. So `copiedArchive` is "the last file shared in any way", not an
   archive. `WholeAppBackup.create` (`WholeAppBackup.kt:30`) treats it as the backup only because A7 shares nothing
   else. Better: name what it holds (for example `lastSharedFileCopy`) and use the same word for the parameter.
   Reason to keep: the plan named the class `ArchiveCopyingShare`.

4. **The "picked files" step is written twice.** `WholeAppBackup.kt:35` and `WholeAppDeviceLibraryTest.kt:84` both build
   `listOf(ImportedLocalBookFile(displayName = …, temporaryPath = …))` and assign it to `fakes.pickedBookFiles`. Better:
   one fake method, for example `fakes.pick(path)`, used by both.

5. **`WholeAppBackup` takes the whole `WholeAppFakes`** (`WholeApp.kt:41`, `WholeAppBackup.kt:16`). It uses only three
   parts: `time`, `copiedArchive` and `pickedBookFiles`, one of which it writes. Its siblings in `WholeApp.kt:37-44`
   receive only the parts they use (`time`, `database`, `cloudKit`, `pushHandlers`). Passing the whole object hides
   that this helper changes fake state. Better: pass `time`, the share copy and the picker, as the siblings do.

6. **The covers folder path is built again, now a fifth time.** `WholeAppBackupFromSettingsTest.kt:48` rebuilds
   `documentsDirectoryPath / "covers"`. The same path is in `commonMain/.../books/BookCoverStorage.kt:13` (the owner, in a
   private field), `backup/DatabaseBackupManager.kt:100` and `:352`, and `backup/RestoreCleanupManager.kt:38`. Under
   architecture rule 13, files are read through their owner. Better: let `BookCoverStorage` give the cover
   file or its folder, and read it from there in the test. Reason to keep: the test reads only what is on disk, so it
   checks the layout without relying on the owner.

7. **The archive layout is stated again in the test helper.** `WholeAppBackup.kt:46` repeats `"libra.sqlite"` (private
   `ARCHIVE_DB_ENTRY_NAME`, `commonMain/.../backup/DatabaseBackupManager.kt:36`). `WholeAppBackup.kt:50` repeats the
   `"covers/"` prefix (`DatabaseBackupManager.kt:121`, `:270`). `entryBytes` (`WholeAppBackup.kt:52-55`) reads ZIP with
   `java.util.zip.ZipFile`, while production reads archives with `epub/ZipArchive.kt`. Reason to keep: the plan asks for
   JDK zip on purpose. The archive layout is a compatibility contract, so a separate reader that states it itself is
   arguably the point of the test. Recorded so someone can decide; if kept, a comment at `entryBytes` saying the
   reader is separate on purpose would stop the next person from "deduplicating" it.

8. **Waiting for a task result is written twice, and one check can never fail.** `create` (`WholeAppBackup.kt:24-29`)
   waits until the task is Done or Failed, reads the value again and then checks it. `pickRestoreFile` (`:37-41`) spells
   out a second "is final" check. Its closing `checkNotNull(maintenance.restoreTask.value)` (`:41`) cannot fail,
   because the wait already required Done or Failed. Better: one private helper that waits for a final value of a
   `StateFlow` and returns it, with no second read and no `checkNotNull`.

9. **`database(archive)` sounds like a read but writes a file.** `WholeAppBackup.kt:44-48` writes the extracted
   `libra.sqlite` into the app's database folder under a fixed name `"whole-app-backup.db"`, a literal inside the
   function. A second call overwrites the file that an earlier returned `WholeAppDatabase` still points to. Better: a
   name that says it extracts (for example `extractDatabase`), with the file name as a named constant.

10. **`RecordingShare.shareFile` passes on a return value that never changes.** `WholeAppFakes.kt:237` returns
    `archiveShare?.shareFile(...) ?: true`, which suggests the copying share can answer differently. It always returns
    `true` (`:222`). Better: call it for the copy, then `return true`.

11. **The A8 test uses an unnamed reading place.** `WholeAppBackupFromSettingsTest.kt:71` builds
    `StoredReadingPlace(ReflowableTextAnchor(0, 120), 0.02f, …)` with positional numbers. The A7 test in the same file
    uses named arguments (`:39`). Better: named arguments, the same as line 39.

## Coverage

Files read in full at d57d889b: `AppStatePreparation.kt`, `WholeApp.kt`, `WholeAppBackup.kt`,
`WholeAppBackupFromSettingsTest.kt`, `WholeAppBackupRestoreTest.kt`, `WholeAppDatabase.kt`, `WholeAppFakes.kt`,
`WholeAppReader.kt`, `WholeAppTestSupport.kt`, `VirtualTime.kt`, and the task file.
Read in part: `WholeAppSettings.kt`, `WholeAppRemotePushTest.kt`, `WholeAppDeviceLibraryTest.kt`,
`DatabaseBackupManager.kt`, `LibraBackupArchive.kt`, `DatabaseMaintenanceController.kt`.

Searched for:
- archive entry names (`libra.sqlite`, `covers/`) and zip readers (`ZipFile`, `ZipArchive`, `LibraBackupArchive`);
- builders of the covers folder path;
- `pickedBookFiles` / `ImportedLocalBookFile`;
- terminal waits on `BackupTask` / `RestoreTask`;
- `backUpDatabase` callers and the A/B tab setup, plus the epoch literal and `createTime`/`startApp`;
- `databaseFileBytes` (still used by `WholeAppRemotePushTest`);
- `stored*(…, database)` readers.

Not done: did not read `WholeAppUserData.kt` or `WholeAppLibrary.kt` in full; did not check the other whole-app tests
for further copies of the share or restore setup beyond the searches above.
