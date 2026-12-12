# Reference: libra T10 (restore start), `git diff fb183cb3 c2ad0ce8`

Paths under `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/`, lines at c2ad0ce8.
Test = `WholeAppBackupRestoreTest.kt`, Prep = `AppStatePreparation.kt`, Fake = `FakeCloudKit.kt`.
Merged items: 30. Kept: 20. Rejected: 10. Found by both audits: 16 (15 kept).

## Kept

- **R1.** Fake:26,29,63. Pull cursors are kept in a separate list next to `recordedCalls`, outside `Log`/`Mark`/`since`, so they cannot be scoped to one exchange the way calls and pushes are. Harm: medium. Source: both (a1#1, a2#4).
- **R2.** Test:80-81. The `SyncExchange` from `exchangeAfter` is dropped. The cursor is read from the fake's whole history with `.first()`, unlike siblings that use `exchange.cloud` (WholeAppPeerPlaceTest:38-39, WholeAppSyncReceiveTest:51-52). Harm: medium. Source: both (a1#2, a2#5).
- **R3.** Test:89-136. `stageBackupOverLaterData` (47 lines) places the book, writes the backup state, backs up, advances the clock, writes the later state and stages the restore. Harm: medium. Source: both (a1#3, a2#1).
- **R4.** Test:89,95,123 (callers 38,58). Mode flag: `syncEnabled: Boolean` switches two `if` branches and the session flag inside the shared helper. Harm: medium. Source: both (a1#4, a2#2).
- **R5.** Test:89,113,120-121,135; callers 38,46,58,60. Returns `Pair<Bookmark, Bookmark>`. Callers derive the book id from `x.bookId`, and the pair is destructured again inside the helper (120). Harm: low. Source: both (a1#6, a2#3).
- **R6.** Prep:142-152, used at Test:95,123. `saveSyncCursor(cursor, updatedAt)` also hard-codes AVAILABLE, SYNCED and `lastSuccessfulSyncEpochMillis`. At Test:123 it marks a sync-off database "SYNCED". The name hides this. Harm: medium. Source: both (a1#7, a2#7). Prescribed by task: one write through `saveCloudKitState` (only the name and hidden values are the problem).
- **R7.** Test:63-71 vs WholeAppSync.kt:99-107, WholeAppRemotePushTest.kt:35-43. Hand-built `SyncReadingStateRecord` with `lastOpened = updated`, finished/deleted null repeats the builder inside `WholeAppSync.receivePeerPlace`. Harm: low. Source: both (a1#9, a2#6).
- **R8.** Test:97-106 vs WholeAppSyncReceiveTest.kt:104-113. Full 8-field `Bookmark` literal ("First Bell", chapter 0, offset 30) copies the sibling fixture; there is no shared bookmark builder. Harm: low. Source: both (a1#10, a2#16).
- **R9.** Test:47-48,51 vs WholeAppTestSupport.kt:38-42. `library.libraryBooks.single()` + `reader.openBook(book.id)` re-implements `openOnlyBook()`, which A10 in the same file uses (85). Harm: low. Source: both (a1#11, a2#11).
- **R10.** Test:94/42-43, 95/81, 111/49, 112/45. Backed-up values (`COLLECTIONS`, `Dark`, `"cursor-from-backup"`, `4`, `"Favorites"`) are written in setup and repeated as bare literals in assertions. The change removed the old file's `BACKED_UP_TAB`/`LATER_TAB` constants. Harm: low. Source: both (a1#13+#14, a2#8+#9).
- **R11.** Test:94,111,112,122,129,132. Positional `null` and Boolean arguments (`saveSession(AppTab.COLLECTIONS, null, syncEnabled, ...)`, `saveBookReview(bookId, null, 4, null, ...)`). Line 122 names only some of them. Siblings use named arguments (WholeAppBackupFromSettingsTest.kt:68,73; WholeAppCloudKitStartTest.kt:77). Harm: low. Source: both (a1#15, a2#10).
- **R12.** Test:108,125 vs 104-105,111-112,124,128-132. Stores get the clock `time::nowEpochMillis`, while every write passes an explicit `backedUpAt`/`later`. They agree only because the clock is not moved between them. Harm: low. Source: both (a1#16, a2#12).
- **R13.** Prep:156. `libraryStore { 0L }` gives a read-only lookup a clock it never uses, and `0L` reads like a real time. Harm: low. Source: both (a1#17, a2#17). Pre-existing.
- **R14.** Test:29-34. `prepareHost()` grants Pro for both tests, but only A10 (sync) needs it. In A9 this suggests Pro matters to the restore. Harm: low. Source: both (a1#21, a2#15). Partly prescribed by task ("Pro in `fakes`" for the direct start).
- **R15.** Prep:213-214, 238, 243 vs 136-138. `ProviderConnectionStore`/`ProviderSyncStateStore` are each built twice inline, while the other stores are fields. Harm: low. Source: both (a1#25, a2#19). Pre-existing.
- **R16.** Prep:143-144 vs 136-138. `saveSyncCursor` builds new `UserDataSyncReadStore`/`UserDataSyncWriteStore` on every call, with positional `(database, logger)`. Other stores are named-argument fields. Harm: low. Source: audit 1 (a1#8).
- **R17.** Test:62,83,86. `newPlace` holds a `ReflowableTextAnchor`, but in this file "place" is `StoredReadingPlace` (27 `backedUpPlace`, compared via `.anchor` at 52). Harm: low. Source: audit 1 (a1#23).
- **R18.** Test:38,58,97,107,120,128. Locals `x`, `y` and ids `"X"`/`"Y"`/`"Z"` do not show their roles (deleted by peer, kept, later-only). Harm: low. Source: audit 1 (a1#24). Prescribed by task (the A10 spec names X and Y).
- **R19.** Test:128. The later-only bookmark "Z" is `x.copy(...)`, so it keeps X's position and "First Bell" preview and reads as a renamed X, not as different data. Harm: low. Source: audit 2 (a2#13).
- **R20.** Test:91 (old lines 46-49 removed). The deleted comment said why the book is not part of the restore check: the start rescans the device folder. The new test depends on this (book from disk, id stable across restore at 46) but does not say so. Harm: low. Source: audit 2 (a2#21).

## Rejected

- a1#5 (Test:92-114 vs 119-133, duplicated write sequence): the blocks do different jobs (first write vs delete-and-replace; place written differently), so one `writeUserData` would not fit both. R3 covers the length.
- a1#12 / a2#14 (Test:59,117, `advanceBy(1.seconds)` magic value): a two-line idiom whose meaning ("later") is clear from `later`/`changedAt`. Taste.
- a1#18 (Prep:140, clock forced on every caller): prescribed by task ("one access to `LibraryStore` with a given clock"), and callers really need different times (scan, place, test clock).
- a1#19 (Test:91,96, repeated `bookIdOf`): this is the established sibling pattern (WholeAppPeerPlaceTest:35-36). Changing `prepareDeviceBook` is outside the task, and the cost is negligible.
- a1#20 (Test:134, assertion in setup helper): a failed stage fails the test either way, with a clear message. Taste.
- a1#22 (Test:26, `backedUpAt` alias): the named alias is fine, and the item does not name a concrete fix.
- a1#26 (Prep:229-264, long `recordInterruptedCloudEpubImport`): one cohesive scenario setup. Not a mix of jobs.
- a1#27 (WholeAppRemotePushTest:83-87 `newTime()`): the file is not touched by the change.
- a2#18 (Prep:161-169, same value as clock and argument): both come from `place.updatedAtEpochMillis`, so they cannot diverge.
- a2#20 (Prep:176-180 vs `prepareSyncedApp`, `theme` not forwarded): no caller of `prepareSyncedApp` needs a theme, and adding it would be an unused parameter.
