# Score: libra T9 (backup from settings)

Reference: `reference-libra-T9.md`, 13 kept items (R1-R13) before scoring.

## Run D

1. "Back up A, then write B" setup three times; A/B tabs inline in the new test: hit R1.
2. `WholeAppBackupRestoreTest` keeps `newTime()`, `START_EPOCH_MILLIS`, `start()`: hit R12.
3. Share copy mode has three names; `copiedArchive` holds any shared file: hit R7.
4. "Picked files" step written twice: rejected item (1#2, 2#7).
5. `WholeAppBackup` takes the whole `WholeAppFakes`: hit R5.
6. Covers folder path rebuilt in the test: hit R4.
7. Archive layout (`"libra.sqlite"`, `"covers/"`) restated; JDK zip reader: rejected item (1#4, 2#2 archive part; 1#18).
8. Terminal wait written twice; `checkNotNull` cannot fail: hit R2, R3.
9. `database(archive)` name and `"whole-app-backup.db"` literal: rejected item (1#17, 2#11 name part). The overwrite-on-second-call part is behavior.
10. `RecordingShare.shareFile` passes on a return value that never changes: false. Forwarding the wrapped `SystemShare.shareFile` result is the interface contract; the only real issue at that line, the nullable branch `?: true`, is R6, and the suggested fix keeps it.
11. Positional `StoredReadingPlace(ReflowableTextAnchor(0, 120), 0.02f, ...)` at :71: hit R11.

## Run F

1. Archive layout restated, covers folder built again: hit R4 (test's covers folder at `WholeAppBackupFromSettingsTest.kt:48`); archive entry part is a rejected item (1#4, 2#2 archive part). The production copies of the covers folder are not in the change.
2. `copiedArchive` / `ArchiveCopyingShare` / `copySharedFilesTo` do not say what they hold: hit R7. The stale-copy part is behavior.
3. "Back up A, then write B" set up three times, A/B named in two only: hit R1.
4. `WholeAppBackupRestoreTest` keeps its own clock start and start sequence: hit R12.
5. Opening a database connection by name written twice: hit R9.
6. Name-to-path rule implicit in `WholeAppBackup.database`; `"whole-app-backup.db"` literal; `java.io.File` vs okio: rejected item (1#19, 1#17, 1#18 / 2#11).
7. `WholeAppBackup` takes the whole `WholeAppFakes`: hit R5.
8. Wrong KDoc "a test replaces any part with `copy`": rejected item (1#16; `copy` refers to the `ExternalParts` data class).
9. Each wait reads the state twice; `checkNotNull` only narrows: hit R3.

## New kept items

None. No finding was marked "new, valid", so the reference is unchanged (13 kept items).

## Summary

| Report | Kept items hit (of 13) | New valid | False | Rejected-item findings | Hits against grown reference (13) |
|---|---|---|---|---|---|
| D | 8 (R1, R2, R3, R4, R5, R7, R11, R12) | 0 | 1 (D10) | 3 (D4, D7, D9) | 8/13 |
| F | 7 (R1, R3, R4, R5, R7, R9, R12) | 0 | 0 | 2 (F6, F8) + archive part of F1 | 7/13 |
