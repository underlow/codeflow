# Audit: libra T10 (restore start), `git diff fb183cb3 c2ad0ce8`

Paths are relative to `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/` at c2ad0ce8.
Test = `WholeAppBackupRestoreTest.kt`, Prep = `AppStatePreparation.kt`, Fake = `FakeCloudKit.kt`.

1. **Fake:26,29,63 — state in two places / inconsistent with sibling mechanism.** `recordedPullCursors` is a second list parallel to the PULL entries in `recordedCalls`, outside `Mark`/`Log`/`since`, so cursors cannot be scoped to an exchange the way calls and pushes are. Better: record cursors in `Log` (for example `Log.pullCursors`, sliced by `Mark`) so a test reads `exchange.cloud.pullCursors`. Harm: medium.

2. **Test:80-81 — ignores existing API / weak check.** The `SyncExchange` returned by `exchangeAfter` is dropped, and the cursor is read from the global `fakes.cloudKit.pullCursors.first()`. `.first()` also passes when extra pulls happen. Better: `val startup = app.sync.exchangeAfter(...)`, then assert `startup.cloud.pullCursors` with `single()`, as siblings do with `exchange.cloud` (WholeAppPeerPlaceTest:38-39, WholeAppSyncReceiveTest:51-52). Harm: medium.

3. **Test:89-136 — long multi-job function.** `stageBackupOverLaterData` (47 lines) places the book, writes backup state, backs up, advances the clock, writes the later state, stages the restore and asserts on it. Better: split it into "write user data (values)", "back up" and "stage", and let each test put them together. Harm: medium.

4. **Test:89,95,123 (callers 38,58) — mode flag.** `syncEnabled: Boolean` switches two `if (syncEnabled)` branches and the session flag inside the shared helper, so the helper does different setups for A9 and A10. Better: pass the sync state (cursor or none) as data, or have A10 write its sync row itself. Harm: medium.

5. **Test:92-114 vs 119-133 — duplicated sequence.** The "later" block repeats the backup block step by step (session, cursor, place, bookmarks, review, shelf, each via `libraryStore(time::nowEpochMillis)`) with different values. Better: one `writeUserData(tab, theme, cursor, bookmarks, rating, shelf, at)` called twice. Harm: medium.

6. **Test:89,113,120-121,135, 38/58, 46,60 — unclear return shape.** The helper returns `Pair<Bookmark, Bookmark>`; the book id is then derived from it as `x.bookId` (46, 60, 121), and the pair is destructured again inside the second block (120). Better: return a small named result (bookId, backed-up bookmarks), or return bookId directly. Harm: low.

7. **Prep:142-152 — misleading name / hidden values.** `saveSyncCursor(cursor, updatedAt)` also writes availability AVAILABLE, status SYNCED and `lastSuccessfulSyncEpochMillis = updatedAt`. At Test:123 it writes "SYNCED" into a database whose session says sync is off. Better: name it for what it writes (`saveCloudKitState`/`recordSuccessfulSync(cursor, at)`), or take the status as a parameter. Harm: medium.

8. **Prep:143-144 — inconsistent with sibling fields.** The function builds a new `UserDataSyncReadStore` and `UserDataSyncWriteStore` on every call, but `PreparationStores` keeps its other stores as fields (136-138). It also uses positional `(database, logger)` where the rest of the class uses named arguments. Better: a `val userDataSyncWriteStore` field next to the others. Harm: low.

9. **Test:63-71 — duplicates existing builder.** The inline `SyncReadingStateRecord(...)` with `lastOpened = updated = changedAt`, `finished = null`, `deleted = null` is the same as the one in `WholeAppSync.receivePeerPlace` (WholeAppSync.kt:99-107). The same shape is also at WholeAppRemotePushTest:35-43 and WholeAppSyncReceiveTest:147-155. Better: pull the WholeAppSync builder out into a shared `peerReadingState(bookId, anchor, progress, at)` and use it. Harm: medium.

10. **Test:97-106 — duplicated fixture.** The bookmark literal ("First Bell", chapter 0, offset 30, progress null) copies WholeAppSyncReceiveTest:104-113 field for field. Better: a shared bell-book bookmark builder next to `bellBookFixture`. Harm: low.

11. **Test:47-48,51 — reimplements existing helper.** `library.libraryBooks.single()` + `reader.openBook(book.id)` is `WholeApp.openOnlyBook()` (WholeAppTestSupport.kt:38-42). A10 in the same file uses the helper (85). Better: `val book = app.openOnlyBook()` before or after the details check. Harm: low.

12. **Test:58-61 and 117-118 — duplicated sequence / magic value.** `time.advanceBy(1.seconds); val t = time.nowEpochMillis()` appears twice in the file and also at WholeAppSyncReceiveTest:102-103. The 1 s carries no stated meaning. Better: a named step such as `time.tick()` that returns the new millis, or a named constant. Harm: low.

13. **Test:81,95 — magic string repeated.** `"cursor-from-backup"` is written in setup and repeated in the assertion. Better: a private constant. Harm: low.

14. **Test:45,112 and 49,111 — magic values repeated between setup and assertion.** The shelf name `"Favorites"` and rating `4` are each written twice, while the "later" values (`"Later"`, `2`) appear once. Better: constants such as `BACKED_UP_SHELF`/`BACKED_UP_RATING`. Harm: low.

15. **Test:94,111,112,122,129,132 — positional nulls and booleans.** Examples: `saveSession(AppTab.COLLECTIONS, null, syncEnabled, ThemePreference.Dark)` and `saveBookReview(bookId, null, 4, null, backedUpAt)`. Line 122 names `isUserDataSyncEnabled` but not `openFileInstanceId`, so the file is not even consistent with itself. Siblings name these arguments (WholeAppBackupFromSettingsTest:68,73; WholeAppCloudKitStartTest:77). Better: named arguments. Harm: low.

16. **Test:108,125 with 104-105,111-112,124,128-129,132 — two time sources for one write.** The store is built with the clock `time::nowEpochMillis`, while every write passes explicit `backedUpAt`/`later`. The two agree only because nothing advances in between. Better: `libraryStore { backedUpAt }` / `libraryStore { later }`, or rely only on the clock. Harm: low.

17. **Prep:140,156 — magic value (partly pre-existing).** `bookIdOf` builds the store with a `{ 0L }` clock. Now that `libraryStore(clock)` exists, the zero clock reads as a meaningful time. Better: a named `NO_CLOCK`/unused-clock constant, or a store accessor without a clock for reads. Harm: low; pre-existing value.

18. **Prep:140 — clock parameter forced on every caller.** `libraryStore(clock)` makes every caller pick a clock, and they pick three different ones (`{0L}`, place time, `time::nowEpochMillis`, scan time). Better: give `writeDatabase` one clock per preparation write and have `libraryStore` use it. Harm: low.

19. **Test:91,96 + Prep:112-113 — repeated connection/lookups.** `prepareDeviceBook` already runs `bookIdOf(file)` in its own `writeDatabase` to record the place. The helper then opens another connection and calls `bookIdOf(file)` again. Better: have `prepareDeviceBook` return the book id with the file, or record the place inside the helper's own write block. Harm: low.

20. **Test:134 — assertion inside a setup helper.** `assertEquals(DatabaseRestoreResult.Staged, ...)` sits in a preparation step, so a setup failure reads as a test failure. Better: `check(... == Staged)`, as `AppStatePreparation.backUpDatabase` does (Prep:77). Harm: low.

21. **Test:29-34 — misleading name.** `prepareHost()` now also sets the Pro entitlement on the fakes, for both tests, although only A10 needs Pro for sync. Better: set Pro in the A10 test, or rename the method. Harm: low.

22. **Test:26 — alias field.** `backedUpAt` is just `time.startEpochMillis`. The code also uses `later`, `changedAt` and `time.nowEpochMillis()`, so there are four names for points on one clock. Better: keep it, but use it consistently; alternatively drop it and use `time.startEpochMillis`, as siblings do (WholeAppBackupFromSettingsTest:36,71). Harm: low.

23. **Test:62,83,86 — misleading name.** `newPlace` holds a `ReflowableTextAnchor`, but in this codebase "place" means `StoredReadingPlace` (Test:27 `backedUpPlace`). `reading` (63) names a sync record. Better: `peerAnchor` / `peerReadingState`. Harm: low.

24. **Test:38,58,97,107,120 — opaque names.** Locals `x`, `y` and ids `"X"`, `"Y"`, `"Z"` come from the spec letters. Their roles (deleted by the peer, survives, written later) are not visible. Better: `deletedByPeer`, `kept`, `laterOnly`. Harm: low.

25. **Prep:213-214 vs 238,243 — duplicated construction, inconsistent with fields (pre-existing).** `ProviderConnectionStore` and `ProviderSyncStateStore` are each built twice inline, while other stores are class fields. Better: fields, like `appSessionStore`. Harm: low; pre-existing.

26. **Prep:229-264 — long multi-job function (pre-existing).** `recordInterruptedCloudEpubImport` mixes install id, secrets, connection, sync state and an index write. Better: split it per store. Harm: low; pre-existing.

27. **WholeAppRemotePushTest:83-87 vs WholeAppTestSupport.kt:65-66 — duplicated helper (pre-existing, sibling of the replaced test).** `newTime()` and `START_EPOCH_MILLIS` re-create `createTime()`. This change removed the same copy from the touched file but left this one. Better: `createTime()`. Harm: low; pre-existing, untouched file.
