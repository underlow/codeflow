# Review: libra task 09 (backup from settings), 89620baa..d57d889b

All paths below are under `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/` unless
they start with `composeApp/`. Line numbers are at d57d889b.

## Problems

### 1. The backup archive layout is written down again in the test helper and the test

- `WholeAppBackup.kt:46` reads the entry `"libra.sqlite"`; the same name is
  `ARCHIVE_DB_ENTRY_NAME` at `composeApp/src/commonMain/kotlin/me/underlow/libra/backup/DatabaseBackupManager.kt:36`
  (private).
- `WholeAppBackup.kt:50` builds `"covers/$name"`; the backup writes the same prefix at
  `DatabaseBackupManager.kt:121`.
- `WholeAppBackupFromSettingsTest.kt:48` builds the covers folder as `documentsDirectoryPath / "covers"`; the
  same folder is built at `DatabaseBackupManager.kt:97`, `DatabaseBackupManager.kt:352`,
  `composeApp/src/commonMain/kotlin/me/underlow/libra/backup/RestoreCleanupManager.kt:38` and
  `composeApp/src/commonMain/kotlin/me/underlow/libra/books/BookCoverStorage.kt:13`. Older tests repeat it too
  (`composeApp/src/androidUnitTest/kotlin/me/underlow/libra/backup/DatabaseBackupManagerProgressTest.kt:28`, `:260-261`).

What is wrong: the database entry name, the cover entry prefix and the covers folder are each held in several
places; the covers folder alone in four production places.
What to change: keep the archive entry names in one internal place (for example next to `LibraBackupArchive`:
a database entry constant and a `coverEntry(name)` function) and the covers folder in one function (for example
on `BookCoverStorage`), and use them from `WholeAppBackup` and the test.
Reason to keep the literals in the test: the archive layout is a compatibility contract (old backups must still
restore), so an independent literal in the test catches a rename of the production constant. If that is the
intent, keep the two archive literals in the test only and still fold the four production copies of the covers
folder into one.

### 2. `copiedArchive` / `ArchiveCopyingShare` / `copySharedFilesTo` do not say what they hold

- `WholeAppFakes.kt:74`, `:83-84`, `:211-224`, `:237`; used at `WholeAppBackup.kt:30`.

What is wrong: with copying on, `RecordingShare` copies every shared file, including a book file sent through
"Share" (same `application/zip` MIME, as the task notes), and `copied` keeps only the last copy and is never
reset. So `copiedArchive` is "the last file shared in this run", not a backup archive. `WholeAppBackup.create()`
returns it after any backup, so a run that shared a book or made an earlier backup gets that older copy, and the
`"No shared backup copy"` message cannot appear in that case. The next person reading `create()` will assume the
returned path is this backup.
What to change: name them by what they do (`FileCopyingShare`, `lastSharedFileCopy`), and in `create()` take the
value before `maintenance.backup()` and require a new one after, the way `pickRestoreFile` compares with
`previous` (`WholeAppBackup.kt:34-39`).

### 3. "Back up state A, then write state B" is set up three times, and A/B are named in two of them only

- `WholeAppBackupFromSettingsTest.kt:68-75` (A = `AppTab.COLLECTIONS`, B = `AppTab.DRIVES` plus a reading place;
  bare tabs again at `:79`).
- `WholeAppBackupRestoreTest.kt:36-46` (`prepareBackupThenLaterState`, constants `BACKED_UP_TAB`, `LATER_TAB`
  at `:64-66`).
- `WholeAppRemotePushTest.kt:63-67` with its own `BACKED_UP_TAB` / `LATER_TAB`.

What is wrong: the same preparation and the same two tab values live in three tests; in the new test nothing
says that `COLLECTIONS` is the backed-up state and `DRIVES` the later one, so a reader has to work out which
assert checks "B is kept".
What to change: move `prepareBackupThenLaterState` into `AppStatePreparation` with an optional block for extra
writes in state B (the new test adds a reading place), and keep `BACKED_UP_TAB` / `LATER_TAB` once beside it.

### 4. `WholeAppBackupRestoreTest` keeps its own clock start and start sequence

- `WholeAppBackupRestoreTest.kt:48` (`newTime()`), `:58-59` (`START_EPOCH_MILLIS = 1_796_083_200_000L`) repeat
  `createTime()` at `WholeAppTestSupport.kt:65-66`, which the new test already uses. The same constant is repeated
  in `WholeAppBackgroundReturnTest.kt:64`, `WholeAppCloudKitStartTest.kt:90`, `WholeAppFirstLaunchTest.kt:80`,
  `WholeAppNormalStartTest.kt:72`, `WholeAppRemotePushTest.kt:87`, `WholeAppScreenRecreateTest.kt:50`.
- `WholeAppBackupRestoreTest.kt:50-55` (`start`) does the job of `startApp` (`WholeAppTestSupport.kt:19-22`)
  without the consent write (consent is in the preparation) and with an extra `advanceBy(STARTUP_SPAN)`.

What is wrong: one start time in eight places; two ways to start the app for the backup tests in one task's
files (the new test uses `startApp`, the old one its own `start`).
What to change: use `createTime()` here (and in the other files when touched); either use `startApp` plus
`advanceBy` or give `startApp` a variant without the consent write.

### 5. Opening a database connection by name is written twice

- `AppStatePreparation.kt:113-125` (`writeDatabase`) and `WholeAppDatabase.kt:20-30` (`read`): both create a
  driver with `LibraDatabase.Schema` and a name, wrap it in `LibraDatabase`, and close it in `finally`.

What is wrong: two copies of the same open/close, now that `WholeAppDatabase` takes a name; only the preparation
copy logs the close.
What to change: let `writeDatabase` use one shared open/close function (for example a top-level
`withLibraDatabase(name) { }` in `WholeAppDatabase.kt`) used by both.
Reason to keep: the preparation runs before the app and has no `VirtualTime`; `WholeAppDatabase` needs `time`
only for `readLibraryStore`, so a shared function without `time` covers both.

### 6. The rule "driver name = file at `getDatabaseFilePath(name)`" is implicit in `WholeAppBackup.database`

- `WholeAppBackup.kt:44-48`: writes bytes to `File(getDatabaseFilePath(name))` and then opens
  `WholeAppDatabase(time, name)`, which resolves `name` through `DatabaseDriverFactory.createDriver`
  (`WholeAppDatabase.kt:21-24`).

What is wrong: the helper works only because the Android driver opens the database by that name in the same
folder as `getDatabaseFilePath` (the task names this fact); nothing at the code ties the two. The copy name
`"whole-app-backup.db"` is a local literal, and the write uses `java.io.File` while the other file helpers in this
package use okio `systemFileSystem` (`AppStatePreparation.kt:92`, `WholeAppBackupFromSettingsTest.kt:49-50`).
What to change: move "write these bytes as database `name` and return a `WholeAppDatabase` for it" into
`WholeAppDatabase.kt` (a companion factory), so the name-to-path rule sits next to the driver open; write with
`systemFileSystem`. `ZipFile` for reading entries is what the task asked for (JDK zip) and can stay.

### 7. `WholeAppBackup` takes the whole `WholeAppFakes`

- `WholeApp.kt:41`; `WholeAppBackup.kt:15-20` (uses `fakes.time`, `fakes.copiedArchive`, `fakes.pickedBookFiles`).

What is wrong: every other helper in `WholeApp.kt:37-44` gets `holder`, `time` and the specific parts it uses
(`WholeAppSync` gets `fakes.cloudKit`, `fakes.pushHandlers`); this one gets the whole fake set, so its
dependencies are not visible from its constructor and it can reach any fake.
What to change: pass `time` like the siblings, and the share copy and the picker list (or a small "pick these
files" function) instead of `fakes`.

### 8. Wrong KDoc on `WholeAppFakes`

- `WholeAppFakes.kt:70`: "a test replaces any part with `copy`".

What is wrong: `WholeAppFakes` is a plain class with no `copy`; parts are replaced by constructor parameters
(`cloud`, and now `copySharedFilesTo`) or by mutating public members. The comment sends a reader looking for a
function that does not exist. (Not written by this task, but in a file it changed.)
What to change: remove the comment, or say that a test picks parts through constructor parameters.

### 9. Each wait in `WholeAppBackup` reads the state twice

- `WholeAppBackup.kt:24-29`: reads `backupTask.value` inside `waitFor` and again after it.
- `WholeAppBackup.kt:37-41`: reads `restoreTask.value` inside `waitFor` and again after it; `checkNotNull` at
  `:41` exists only to narrow the type, since the wait already guarantees a non-null result.

What is wrong: the "finished" condition (`Done || Failed`) and the result are read separately, so a reader has
to check that the second read sees the same value the wait accepted.
What to change: read once after the wait into a local and `check` on that local with the same condition, or
give `VirtualTime` a `waitForValue` that returns the value that satisfied the condition.

## Files read in full

At d57d889b: `AppStatePreparation.kt`, `WholeApp.kt`, `WholeAppBackup.kt`, `WholeAppBackupFromSettingsTest.kt`,
`WholeAppBackupRestoreTest.kt`, `WholeAppDatabase.kt`, `WholeAppFakes.kt`, `WholeAppReader.kt` (all files the
change touches), `WholeAppTestSupport.kt`, `WholeAppSettings.kt`, `WholeAppUserData.kt`; the task file; AGENTS.md /
CLAUDE.md. Parts: `DatabaseMaintenanceController.kt` (40-160), `DatabaseBackupManager.kt` (25-60, 95-135),
`BookCoverStorage.kt` (1-25), `WholeAppRemotePushTest.kt` (50-95), `WholeAppLibrary.kt` (140-160), function list
of `VirtualTime.kt` and `LibraBackupArchive.kt`, test lines of `docs/architecture.md`.

## Searched for

`ZipFile`/`ZipInputStream` and archive readers (none besides the new helper; `LibraBackupArchive` only writes);
`libra.sqlite`, `covers/`, `"covers"` folder construction; `getDatabaseFilePath` users; `backupTask`,
`restoreTask`, `pickAndStageRestore` users; `ArchiveCopyingShare`, `copiedArchive`, `backupFolder`; waits for a
new result (`waitFor(... new ...)`); `1_796_083_200_000L`; `databaseFileBytes`, `stageRestore` users; the default
theme (Sepia, so the theme assert in A7 can fail); `copy` on `WholeAppFakes`.

## Not done

Did not read `docs/architecture.md` beyond its test rules, nor every whole-app test that may share books through
"Share" while copying is on. Did not check detekt output (no builds allowed).
