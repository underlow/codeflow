# Audit: libra T9 (backup from settings), `git diff 89620baa d57d889b`

Paths are relative to `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/`.

1. `WholeAppFakes.kt:74,83-84,150,226-238`. Category: inconsistency with sibling mechanism / mode flag. Problem: a new constructor flag `copySharedFilesTo` and a nullable decorator inside `RecordingShare` switch the share fake. The class KDoc (line 70) says "a test replaces any part with `copy`", and `FakeCloud.withSignInSdk` and the `Fake*` cloud fakes do exactly that. Better: the A7 test builds `fakes.externalParts().copy(device = …copy(share = …))` with a recording-plus-copying share, or `RecordingShare` takes an `onShareFile` hook. Harm: medium.

2. `WholeAppBackup.kt:46,50`, `WholeAppBackupFromSettingsTest.kt:48`. Category: production knowledge copied into the test (CLAUDE.md "never copy production code into a test"), magic values. Problem: the archive layout (`"libra.sqlite"`, `"covers/$name"`) and the covers folder (`documentsDirectoryPath/covers`) repeat the private constants and paths in `DatabaseBackupManager.kt:36,100,121,352` and `RestoreCleanupManager.kt:38`. They will drift silently. Better: one named test constant per fact in `WholeAppBackup`, or expose the production names (`ARCHIVE_DB_ENTRY_NAME`, a covers-dir function) and reuse them. Harm: medium.

3. `WholeAppBackupFromSettingsTest.kt:62-91` vs `WholeAppBackupRestoreTest.kt:36-46,64-66`. Category: duplicated setup / test in the wrong suite. Problem: A8 re-creates the "state A tab COLLECTIONS → `backUpDatabase` → state B tab DRIVES" sequence that `prepareBackupThenLaterState` and `BACKED_UP_TAB`/`LATER_TAB` already provide. The restore-pick test sits in a different class from the restore suite that owns that helper. Better: put A8 in `WholeAppBackupRestoreTest` and reuse (or extend with the reading place) `prepareBackupThenLaterState`. Harm: medium.

4. `WholeAppBackup.kt:24-29` and `:37-41`. Category: one rule decided in several places, a check that cannot fail. Problem: "the task reached a terminal state" is spelled out twice (`Done || Failed` for each task type). `create` re-reads the state after the wait. `checkNotNull(maintenance.restoreTask.value)` at line 41 cannot fail, because the wait already proved the value non-null. Better: one small `awaitResult(flow, previous)` helper that returns the terminal value from the wait. Harm: medium.

5. `WholeAppBackup.kt:22-27` vs `:34-39`. Category: inconsistency within a file. Problem: `pickRestoreFile` waits for a *new* result (`!= previous`), but `create` accepts any terminal value. A second `create()` returns at once on the stale `Done`. The two actions on the same controller follow different rules. Better: both use the same "new terminal result" wait (see item 4). Harm: medium.

6. `WholeAppBackup.kt:15-16,19,30,35`, `WholeApp.kt:41`. Category: wider dependency than needed / inconsistency with siblings. Problem: `WholeAppBackup` takes the whole `WholeAppFakes` but uses only `time`, `copiedArchive` and `pickedBookFiles`. Siblings take narrow parts (`holder, time, database`; `WholeAppSync` gets `fakes.cloudKit, fakes.pushHandlers`). It also copies `fakes.time` into its own `time` field. Better: pass `time` plus the two narrow hooks, the same way as siblings. Harm: low.

7. `WholeAppBackup.kt:35` vs `WholeAppDeviceLibraryTest.kt:80-85`. Category: duplicated sequence. Problem: "wrap a path in `ImportedLocalBookFile` and put it in `fakes.pickedBookFiles`" is written twice: here and in the test-local `pickEpub`. Better: one `WholeAppFakes.pickFile(path, displayName)` used by both. Harm: low.

8. `WholeAppFakes.kt:84` (`copiedArchive`), `:211` (`ArchiveCopyingShare`) vs `:74` (`copySharedFilesTo`). Category: misleading names. Problem: the fake copies *every* shared file, including `.fb2.zip` book shares. Yet the getter and class say "archive", and the getter returns the last copy of any share, not the backup archive. The parameter name says "shared files", so names for the same thing disagree. Better: `lastSharedFileCopy` / `FileCopyingShare`, or keep "archive" and copy only the backup. Harm: low.

9. `WholeAppFakes.kt:83-84`. Category: state in two places / forwarding API. Problem: `copiedArchive` only forwards `archiveShare?.copied`. It is a second public way to reach the same state, added for one caller. Better: `WholeAppBackup` gets the share (or its `copied` reader) directly. Harm: low.

10. `WholeAppFakes.kt:215` vs `:230-233`. Category: inconsistency within a file. Problem: when used inside `RecordingShare`, `ArchiveCopyingShare.shareText` returns `false` while `RecordingShare.shareText` returns `true`. The wrapped instance has a `shareText` contract nobody uses, and its result differs from its wrapper's. Better: a narrow copy function (not a full `SystemShare`) for the A7 use. Harm: low.

11. `WholeAppBackup.kt:44-48`. Category: magic value, hidden shared state, mixed I/O APIs. Problem: the hard-coded file name `"whole-app-backup.db"` is overwritten on each call in the app's database folder. It is written with `java.io.File`, while the rest of the fixture uses okio `systemFileSystem` (`AppStatePreparation`, `ArchiveCopyingShare`, the new test). Better: a named constant (or a name derived from the archive) written with `systemFileSystem`, like the sibling code. Harm: low.

12. `WholeAppBackup.kt:22,33` vs `WholeAppReader.kt:96-101`, `WholeAppLibrary.kt:57-106`. Category: inconsistency with siblings. Problem: here `time.waitFor` runs inside `time.runAction`, so the action is logged only after the wait. Siblings keep the action in `runAction` (or call it directly) and wait outside. Better: run the trigger in `runAction` and the wait after it. Harm: low.

13. `WholeAppBackupFromSettingsTest.kt:84-85` and `:89-90`. Category: copy-pasted assertions. Problem: the same pair "settings unchanged + reading place unchanged" is repeated after each pick. Better: a local `assertCurrentDataKept()`, or keep the pair as one named check. Harm: low.

14. `WholeAppBackupFromSettingsTest.kt:80`. Category: asserting what the test wrote. Problem: `assertEquals(AppTab.DRIVES.name, current.session.selectedTab)` checks the tab the test itself saved at line 73. It is a precondition, not behaviour. Better: drop it, since items at 84/89 already compare against `current`. Harm: low.

15. `WholeAppBackupFromSettingsTest.kt:71` vs `:40`. Category: magic values / inconsistent style. Problem: `StoredReadingPlace(ReflowableTextAnchor(0, 120), 0.02f, time.startEpochMillis)` uses positional unexplained numbers. The other test in the same file names its arguments (`chapterIndex = 0, characterOffset = 10`). Better: named arguments, consistent with line 40. Harm: low.

16. `WholeAppBackupFromSettingsTest.kt:46,56`. Category: magic value repeated. Problem: the rating `4` is written twice. Better: `val rating = 4`, used in both places. Harm: low.

17. `WholeAppBackupFromSettingsTest.kt:48-50`. Category: wrong owner. Problem: the test reaches into app storage (`getAppDirectories()…/covers`, `list().single()`, `read`) to get cover bytes inline. The other reads of app data go through the `WholeApp*` facades (`storedBookmarks`, `storedReview`, `stored`). Better: a facade read (for example `app.library.coverFile(bookId)` or in `WholeAppBackup`) next to `cover(archive, …)`. Harm: low.

18. `WholeAppBackupFromSettingsTest.kt:76-77`. Category: wrong owner / misuse of a fixture. Problem: the invalid file is written into `preparation.backupFolder`, which is documented (`AppStatePreparation.kt:60`) as "where the backup share leaves its copy". Both A7 and preparation also use that folder as the share target (`:37`). Better: a separate temp file for the invalid pick. Harm: low.

19. `WholeAppBackupFromSettingsTest.kt:83,88`. Category: wrong owner. Problem: the running app's pending-restore state is observed through `AppStatePreparation`, the before-start writer (`AppStatePreparation.kt:43` "State the app finds at start"). Better: the read lives on `app.backup` (for example `hasPendingRestore()`), next to the other observations. Harm: low.

20. `WholeAppBackupFromSettingsTest.kt:72-75`. Category: readability. Problem: `bookIdOf(file).also { recordReadingPlace(it, place) }` hides a write inside an `also` to return the id from the write block. `AppStatePreparation.prepareDeviceBook(…, place)` already handles a place, but it writes into state A. Better: read the id first, then record the place in separate statements. Harm: low.

21. `WholeAppBackupRestoreTest.kt:48,58-59` vs `WholeAppTestSupport.kt:65-66`; `:50-55` vs `WholeAppTestSupport.kt:19-22`. Category: duplicated helper (pre-existing). Problem: `newTime()` and `START_EPOCH_MILLIS` repeat `createTime()` and its literal. `start()` re-implements `startApp` plus a time advance. The new test uses `createTime`/`startApp`, so the two backup suites now differ. Better: use the shared helpers. Harm: low. Pre-existing.

22. `WholeAppBackupRestoreTest.kt:36-46,66`. Category: machinery for one case. Problem: after the A8 move, `prepareBackupThenLaterState` and `LATER_TAB` have one caller, and the comment explains state B for a test that is gone. Better: reuse them from A8 (item 3) or inline them. Harm: low.
