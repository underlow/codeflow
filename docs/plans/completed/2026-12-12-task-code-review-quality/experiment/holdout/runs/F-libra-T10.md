# F — libra T10 (restore start), fb183cb3..c2ad0ce8

## Problems

1. **The cursor record is kept apart from the call log and its marks.**
   `FakeCloudKit.kt:26,29,63` adds `pullCursors` as a separate list next to `Log`/`Mark`/`since` (`FakeCloudKit.kt:30-41`).
   Every other check on what the cloud received goes through `Log`, and `WholeAppSync.exchangeAfter` (`WholeAppSync.kt:61-70`) limits it to one exchange with a mark. `pullCursors` covers the whole fake's life, so `WholeAppBackupRestoreTest.kt:81` uses `.first()` and depends on there being no earlier pull, instead of reading the pull of the exchange it waited for (`SyncExchange.cloud`).
   Change: record the cursor in `Log`, for example as a `pullCursors` list cut by `Mark`, and assert on the `SyncExchange` returned at `WholeAppBackupRestoreTest.kt:80`.

2. **`saveSyncCursor` does more than its name says.**
   `AppStatePreparation.kt:142-152` also writes availability `AVAILABLE`, status `SYNCED` and `lastSuccessfulSyncEpochMillis = updatedAt`.
   At `WholeAppBackupRestoreTest.kt:123`, `saveSyncCursor(null, later)` therefore also records a successful sync at `later` in the "current" database. The call site does not show this.
   Change: name it after what it writes (for example `saveSyncedCloudKitState(cursor, at)`), or pass the status and availability in. Add a KDoc line like its neighbours have (`AppStatePreparation.kt:154`).

3. **The same reading-state record is built by hand in three places.**
   - `WholeAppBackupRestoreTest.kt:63-71`
   - `WholeAppRemotePushTest.kt:35-43`
   - `WholeAppSync.kt:99-107` (inside `receivePeerPlace`)

   All three build `SyncReadingStateRecord` with `lastOpenedAt = updatedAt`, `finishedAt = null`, `deletedAt = null`.
   `receivePeerPlace` also sends the record by push, which A10 must not do (it uses the first pull). That explains why the new test does not call it, but not why the record builder is copied.
   Change: move the record construction into one helper, for example `peerReadingState(bookId, anchor, progress, at)` next to `FakeCloudKit.emptySnapshot`, and use it in all three places.

4. **The bookmark fixture is a copy of one in another test.**
   `WholeAppBackupRestoreTest.kt:97-106` builds `Bookmark(chapterIndex = 0, characterOffset = 30, previewText = "First Bell", progressFraction = null, …)`.
   `WholeAppSyncReceiveTest.kt:104-113` builds the same bookmark, field for field, apart from the id and timestamps.
   Change: one bell-book bookmark helper (id, bookId, at) in the shared support file.

5. **A9 opens the only book by hand while A10 uses the helper.**
   `WholeAppBackupRestoreTest.kt:47,51` repeat `library.libraryBooks.single()` + `reader.openBook(book.id)`, which is `WholeApp.openOnlyBook()` (`WholeAppTestSupport.kt:38-42`). A10 in the same file uses that helper (`WholeAppBackupRestoreTest.kt:85`).
   A9 needs `book.id` before opening to check the rating. `openOnlyBook` returns the card, but A9 opens book details before the reader, so the order would have to change. Otherwise use the helper.

6. **Facts from the backup are written in one place and checked in another as separate literals.**
   | Fact | Written at | Checked at |
   |---|---|---|
   | `"cursor-from-backup"` | `WholeAppBackupRestoreTest.kt:95` | `:81` |
   | `"Favorites"` | `:112` | `:45` |
   | rating `4` | `:111` | `:49` |
   | `AppTab.COLLECTIONS` | `:94` | `:42` |
   | `ThemePreference.Dark` | `:94` | `:43` |

   For the anchor, `backedUpPlace` is already a field (`:27`), so the file does this two ways.
   Change: make these fields or constants, like `backedUpPlace`, so the setup and the checks cannot drift apart.

7. **Positional arguments hide what the values mean.**
   - `saveSession(AppTab.COLLECTIONS, null, syncEnabled, ThemePreference.Dark)` (`WholeAppBackupRestoreTest.kt:94`): the `null` is `openFileInstanceId`. Line `:122` names only the boolean.
   - `saveBookReview(bookId, null, 4, null, backedUpAt)` (`:111`, `:129`): the nulls are `visibleBookId` and `reviewText`, and `4`/`2` are ratings.
   - `createCollectionAndAddBook(bookId, null, "Favorites", backedUpAt)` (`:112`, `:132`).
   - `StoredReadingPlace(ReflowableTextAnchor(1, 300), 0.25f, backedUpAt)` (`:27`, `:124`).
   - `ReflowableTextAnchor(2, 120)` (`:62`).

   `WholeAppRemotePushTest.kt:66` and the old test called `saveSession` with named arguments.
   Change: use named arguments for the nulls, the booleans and the bare numbers.

8. **Setup timestamps come from two sources.**
   In `stageBackupOverLaterData` the explicit times (`backedUpAt`, `later`) and the store clock (`libraryStore(time::nowEpochMillis)`, `WholeAppBackupRestoreTest.kt:108,125`) are both used for the same writes.
   They agree only because `time` has not moved before `:108` and has moved exactly once before `:125`. The bookmark deletions at `:126-127` take their tombstone time from the clock, not from `later`.
   Change: pass `{ backedUpAt }` / `{ later }` to `libraryStore`, as `recordReadingPlace` does with `place.updatedAtEpochMillis` (`AppStatePreparation.kt:162`).

9. **The order "cloud change newer than the restored data" is implicit.**
   `time.advanceBy(1.seconds)` at `WholeAppBackupRestoreTest.kt:59` (and `:117`) is what makes P2 and the X deletion newer than the backup. The task requires this ("позже X", "новее P1"). Nothing names it, so removing the line looks harmless.
   Change: a named constant or a short comment, or derive `changedAt` from `later` explicitly.

10. **The start time is set up two ways.**
    `WholeAppRemotePushTest.kt:83-87` still has its own `newTime()` with `START_EPOCH_MILLIS = 1_796_083_200_000L`, which is `createTime()` (`WholeAppTestSupport.kt:65-66`).
    This task moved `WholeAppBackupRestoreTest` to `createTime()` and deleted its copy, together with the comment `// 2026-12-01T00:00:00Z.` The literal in `createTime` has no such comment.
    `WholeAppRemotePushTest.kt:95-97` (`BACKED_UP_TAB`/`LATER_TAB`) also keeps the old restore-test names, now written inline here as `AppTab.COLLECTIONS`/`AppTab.DRIVES`.
    Change: use `createTime()` in `WholeAppRemotePushTest` and move the date comment to `createTime`.
    Reason to keep: the task allows no edits to the R2 test's expectations. That does not stop changing its time setup, but it is outside this task's files.

11. **Pro is enabled in a third way.**
    `WholeAppBackupRestoreTest.kt:33` sets Pro in `@Before`, repeating `prepareSyncedApp` (`WholeAppTestSupport.kt:30`).
    Reason to keep: the task forbids `prepareSyncedApp` here because it overwrites the session row (`10-restore-start.md`, "Как сейчас"). Recorded only so the repetition is known. A small `enablePro(fakes)` used by both would remove it.

12. **The new `PreparationStores` members have no KDoc.**
    `libraryStore` (`AppStatePreparation.kt:140`) and `saveSyncCursor` (`:142`) have no KDoc, while `bookIdOf` (`:154`) does. `libraryStore` also has no explicit return type.
    `saveSyncCursor` creates a new read and write store on each call, while the other stores are `val` properties (`:136-138`).
    Change: add KDoc and the return type. Make the sync stores properties, as with `appSessionStore`.

13. **Two helpers build a `LibraryStore` from a clock.**
    `PreparationStores.libraryStore(clock)` (`AppStatePreparation.kt:140`) and `WholeAppDatabase.readLibraryStore` (`WholeAppDatabase.kt:16-17`) both do this.
    Reason to keep: one writes before the graph exists, the other reads beside a running app over a separate connection. Recorded only as the same job in two places.

## Files read in full (at c2ad0ce8)
- composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/AppStatePreparation.kt
- composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/FakeCloudKit.kt
- composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/WholeAppBackupRestoreTest.kt
- task 10-restore-start.md; WholeAppTestSupport.kt; WholeAppSync.kt; WholeAppRemotePushTest.kt
- parts of: WholeAppSyncReceiveTest.kt (1-200), WholeAppReader.kt (StoredReadingPlace), UserDataSyncCoordinatorTestSupport.kt and UserDataSyncCoordinatorProGatingTest.kt (fake pullSnapshot), BookReviewStore/UserCollectionStore signatures

## Searched for
saveCloudKitState / incrementalCursor in tests; other fakes recording pull cursors; SyncReadingStateRecord / SyncBookmarkRecord / Bookmark construction in wholeapp tests; LibraryStore construction helpers; openOnlyBook, storedBookmarks, storedReadingPlace, createTime, prepareSyncedApp.

## Not done
Did not read AGENTS.md / CLAUDE.md / docs/architecture.md in full. Did not inspect the production restore/startup code (behavior is out of scope). Did not read the rest of WholeAppSyncReceiveTest.kt past line 200 or the other wholeapp tests in full.
