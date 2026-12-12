# Review D: libra T10 (restore start), fb183cb3..c2ad0ce8

Paths are relative to `composeApp/src/androidUnitTest/kotlin/me/underlow/libra/wholeapp/`.

## Problems

1. **The pull cursor log sits outside the call log and `Mark`/`since`.**
   `FakeCloudKit.kt:25-33,62-63`: each pull is now recorded twice: as `CloudKitCall.PULL` in `recordedCalls` and as a
   cursor in `recordedPullCursors`. `mark()`/`since()`/`Log` do not cover the cursors, so a test cannot ask "which cursor
   did this exchange pull with". `WholeAppBackupRestoreTest.kt:80-81` ignores the `SyncExchange` that `exchangeAfter`
   returns and reads `pullCursors.first()` across the whole run instead.
   Better: add `pullCursors` to `Mark`/`Log` (or record the cursor with the PULL call), so that
   `app.sync.exchangeAfter(...).cloud.pullCursors` gives the cursors of that exchange.

2. **A repeat of the peer reading-state record.**
   `WholeAppBackupRestoreTest.kt:63-71` builds a `SyncReadingStateRecord` with `lastOpened = updated = changedAt` and
   `finished`/`deleted` set to null. `WholeAppSync.kt:98-107` (`receivePeerPlace`) builds the same record field for
   field, and `WholeAppRemotePushTest.kt:35-43` builds a third copy.
   Better: one factory in `WholeAppSync.kt` or the test support, e.g.
   `peerReadingState(bookId, anchor, progressFraction, atEpochMillis)`. `receivePeerPlace` and both tests can then use it.

3. **`saveSyncCursor` writes more than a cursor.**
   `AppStatePreparation.kt:142-152`: the function also sets availability AVAILABLE, status SYNCED and the last
   successful sync time. Its name and parameters do not say so. A caller that only wants a cursor gets a fake "synced"
   state with no warning. `WholeAppBackupRestoreTest.kt:123` uses it to write a null cursor into the current database.
   Better: rename it to something like `saveSyncedCloudKitState(cursor, at)`, or take the status values as parameters.

4. **The cursor literal appears in two places.**
   `"cursor-from-backup"` is in `WholeAppBackupRestoreTest.kt:95` (written) and `:81` (expected). Better: a constant in
   the test.

5. **Positional `null`s and bare numbers in the setup calls.**
   - `WholeAppBackupRestoreTest.kt:94`: `saveSession(AppTab.COLLECTIONS, null, syncEnabled, ThemePreference.Dark)`.
   - `:111`, `:129`: `saveBookReview(bookId, null, 4, null, backedUpAt)`.
   - `:112`, `:132`: `createCollectionAndAddBook(bookId, null, "Favorites", backedUpAt)`.

   A reader cannot tell what each `null` or `4` means without opening the store. `:122` uses a named argument for the
   same call as `:94`, so the two calls are written differently. Better: named arguments. The rating `4`/`2`, the shelf
   names and the theme could also be constants that the assertions at `:43-49` refer to; today the assertions repeat the
   literals.

6. **One flag switches the setup between two scenarios.**
   `WholeAppBackupRestoreTest.kt:89,94,95,123`: `syncEnabled` sets the backed-up session's sync setting and also decides
   whether sync state is written to the backup and to the later data. A9 passes `false` only to skip the cursor writes.
   Keep reason: the two tests share almost all of the setup. Better: write the sync state unconditionally; it does not
   affect A9, because sync is off there. Then the flag only says what the backed-up session holds.

7. **Bookmark fixture repeat.**
   `WholeAppBackupRestoreTest.kt:97-106` builds a `Bookmark` with chapter 0, offset 30 and preview "First Bell", the
   same values as in `WholeAppSyncReceiveTest.kt:104-113`. Better: a shared `bellBookmark(id, bookId, at)` next to
   `bellBookFixture`.

8. **The backup-then-later-state-then-stage sequence is repeated.**
   `WholeAppBackupRestoreTest.kt:115-134` repeats the backup → write later state → `stageRestore` sequence. It is
   also in `WholeAppRemotePushTest.kt:64-68`. Better: an `AppStatePreparation` helper that takes the later write as a
   block, e.g. `stageRestoreOver(later: PreparationStores.() -> Unit)`. Keep reason: only two users so far.

9. **Two places open and close a database connection.**
   `AppStatePreparation.kt:117-129` (`writeDatabase`) and `WholeAppDatabase.kt:20-30` (`read`) do the same job:
   create a driver for the default database, build `LibraDatabase`, run a block, close the driver. They differ only in
   the logger and what they pass to the block. This task added `libraryStore(clock)` (`AppStatePreparation.kt:140`),
   which repeats `WholeAppDatabase.readLibraryStore` (`WholeAppDatabase.kt:16-18`). Better: one connection helper used
   by both.

10. **Stores are built in several places instead of once.**
    `AppStatePreparation.kt:213-214,238,243`: `ProviderConnectionStore` and `ProviderSyncStateStore` are built inline in
    `recordDeviceScan` and in `recordInterruptedCloudEpubImport`, while `appSessionStore` and the others are fields
    (`:136-138`). `saveSyncCursor` builds a new `UserDataSyncReadStore` and `UserDataSyncWriteStore` on each call
    (`:143-144`). Better: fields, like the existing stores.

11. **Values that do not say what they mean.**
    - `bookIdOf` builds its store with the clock `{ 0L }` (`AppStatePreparation.kt:156`). The value is meaningless for a
      read, but nothing says so.
    - In the test, the backup is written with `libraryStore(time::nowEpochMillis)` (`:108`, `:125`), while each write
      passes explicit times (`backedUpAt`/`later`). The two times can differ, so it is unclear which one the store uses.
    - Better: pass `{ backedUpAt }` / `{ later }` to match.

12. **Names hidden by the inner block.**
    `WholeAppBackupRestoreTest.kt:120-121` destructures `x`, `y` and `bookId` again inside the second `writeDatabase`.
    These hide the outer `bookmarks` pair and repeat `bookId = bookIdOf(file)` from `:96`. Better: compute `bookId` once,
    before both blocks, and use it in both.

## Read in full (at c2ad0ce8)

- `AppStatePreparation.kt`, `FakeCloudKit.kt`, `WholeAppBackupRestoreTest.kt`, `WholeAppTestSupport.kt`,
  `WholeAppDatabase.kt`.
- The task file `10-restore-start.md`.

Partly read:

- `WholeAppSync.kt` (60-139).
- `WholeAppRemotePushTest.kt` (1-80).
- `WholeAppSyncReceiveTest.kt` (60-175).
- The function list of `UserDataSyncWriteStore.kt`.

## Searched for

- `saveCloudKitState` and `incrementalCursor =` in tests.
- `UserDataSyncWriteStore(` everywhere.
- `LibraryStore(` and `libraryStore` in `wholeapp`.
- `SyncReadingStateRecord(`, `SyncBookmarkRecord(` and `Bookmark(` in `wholeapp`.
- `answerNextPull`, `saveBookReview`, `createCollectionAndAddBook`, `pullCursors` and `saveSyncCursor`.

## Not done

- Did not read the storage tests that build `UserDataSyncWriteStore`, which might have their own sync-state helpers.
- Did not check `bellBookFixture` or `WholeAppReader`/`WholeAppUserData` for similar helpers.
- Did not check the main-code start path (`AppGraphDatabaseInit`).
