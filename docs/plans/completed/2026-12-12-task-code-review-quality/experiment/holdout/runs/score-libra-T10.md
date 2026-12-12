# Score: libra T10 (restore start)

Reference: `reference-libra-T10.md`, 20 kept items (R1-R20) before scoring.

## Run D

1. Pull cursor log outside `Log`/`Mark`/`since`; test ignores `SyncExchange`: hit R1, R2.
2. Repeat of the peer reading-state record: hit R7.
3. `saveSyncCursor` writes more than a cursor: hit R6.
4. `"cursor-from-backup"` literal in two places: hit R10.
5. Positional `null`s and bare numbers, assertions repeat literals: hit R11 (and R10).
6. `syncEnabled` flag switches the setup: hit R4.
7. Bookmark fixture repeat: hit R8.
8. Backup, later state, stage sequence repeated in `WholeAppRemotePushTest:64-68`: false. The shared part is three one-line calls of the existing preparation API (`backUpDatabase`, `writeDatabase`, `stageRestore`); the sibling file is not in the change. Taste.
9. `writeDatabase` vs `WholeAppDatabase.read`; `libraryStore(clock)` repeats `readLibraryStore`: false. The connection code is pre-existing and does different jobs (preparation writes with logging, `PreparationStores` receiver; read beside a running app). `libraryStore` is a one-line constructor call on a different receiver.
10. Provider stores built inline; `saveSyncCursor` builds stores per call: hit R15, R16.
11. `{ 0L }` clock in `bookIdOf`; `time::nowEpochMillis` vs explicit times: hit R13, R12.
12. `x`, `y`, `bookId` destructured again at 120-121: hit R5.

## Run F

1. Cursor record apart from `Log`/`Mark`; `.first()` instead of `SyncExchange.cloud`: hit R1, R2.
2. `saveSyncCursor` does more than its name says: hit R6.
3. Reading-state record built in three places: hit R7.
4. Bookmark fixture copied from `WholeAppSyncReceiveTest`: hit R8.
5. A9 opens the only book by hand: hit R9.
6. Backup facts written and checked as separate literals: hit R10.
7. Positional arguments (`saveSession`, `saveBookReview`, `createCollectionAndAddBook`, `StoredReadingPlace`, `ReflowableTextAnchor`): hit R11.
8. Setup timestamps from two sources: hit R12.
9. `advanceBy(1.seconds)` makes the order implicit: rejected item (a1#12 / a2#14).
10. `WholeAppRemotePushTest.newTime()` duplicates `createTime()`: rejected item (a1#27, file not touched by the change).
11. Pro enabled in `@Before`, repeating `prepareSyncedApp`: false. A one-line assignment; the task forbids `prepareSyncedApp` here, and the finding itself gives a keep reason. Not R14 (R14 is Pro granted to both tests).
12. New `PreparationStores` members lack KDoc and a return type; `saveSyncCursor` builds stores per call: hit R16. The KDoc part contradicts the project rule (AGENTS.md "Comments": default is no comment); the return type is taste.
13. Two helpers build a `LibraryStore` from a clock: false. Same as D9; a one-line constructor call in two different contexts, and the finding itself gives a keep reason.

## New kept items

None. No finding was marked "new, valid", so the reference is unchanged (20 kept items).

## Summary

| Report | Kept items hit (of 20) | New valid | False | Rejected-item findings | Hits against grown reference (20) |
|---|---|---|---|---|---|
| D | 13 (R1, R2, R4, R5, R6, R7, R8, R10, R11, R12, R13, R15, R16) | 0 | 2 (D8, D9) | 0 | 13/20 |
| F | 10 (R1, R2, R6, R7, R8, R9, R10, R11, R12, R16) | 0 | 2 (F11, F13) | 2 (F9, F10) | 10/20 |
