Audit of `git diff c1e03255 d815b0f3` (T03, menu reads) in /Users/underlow/Projects/upmusic. I read every touched file in full at d815b0f3 and searched the repo for similar code. I only used git show, diff and grep. Paths are relative to Packages/UpMusicData unless stated otherwise.

1. **Sources/UpMusicData/MenuReads.swift:22-35** — Duplicates existing code and bypasses the existing helper.
   - Problem: `menuTracks` reaches into `entry.modelRead`, `entry.storage` and `entry.collections` and rewrites by hand the job of `ListEntry.query`/`library` (LibraryListEntry.swift:46-57): `ListScope` → `scope.read` → reader call. Its `orderedTrackIDs(list.query, library: library, fields: list.fields, matches: list.matches, limit: 1)` line copies LibraryTrackList.swift:94.
   - Better shape: add a sync `query`/`unscoped` to `ListEntry` and build `menuTracks` on it, sharing the reader call with `orderedTrackIDs`.
   - Harm: high.

2. **MenuReads.swift:25** — Inconsistent with sibling code.
   - Problem: the missing-library answer is the literal `.noTracks`, while every sibling read uses the `MissingLibrary` constants (QueryResolution.swift:58, used throughout LibraryTrackList*.swift).
   - Better shape: a `MissingLibrary.menuTracks` constant, or let item 1's helper return nil.
   - Harm: low.

3. **Sources/UpMusicDataStorage/LibraryCollectionsStorage.swift:11-17 and LibraryTrackListStorage.swift:10-16** — Duplicated code; misleading name; wrong layer.
   - Problem: `readMenu` has the same body as the async `read` next to it, in both storages. The storage layer also names its caller ("Menu"), while the data-layer adapters call the same thing a plain `read` overload (LibraryCollectionsReading.swift:43, LibraryTrackListReading.swift:69).
   - Better shape: one name for both layers, e.g. a sync `read` overload in storage (as `DatabaseConnection` does: sync and async `read`).
   - Harm: medium.

4. **Sources/UpMusicData/LibraryCollectionsReading.swift:7 and LibraryTrackListReading.swift:7** — Overloads that differ only by async; constraints copied from the async version.
   - Problem: the protocol's sync `read` keeps `@Sendable` and `Value: Sendable`, which a non-escaping sync read does not need (storage `readMenu` drops them).
   - Problem: the sync/async overload pair makes closure literals ambiguous. Tests/UpMusicDataTests/ModelReadTests.swift:13, 28 and 36 had to gain `() async throws -> Int in` / `() async -> Int in` just to pick an overload.
   - Better shape: drop the unneeded constraints, and give the sync form a distinct label or name.
   - Harm: medium.

5. **LibraryCollectionsReading.swift:18 and LibraryCollectionsStorage.swift:27-29** — Wrong owner.
   - Problem: a plays-history read (`plays(ids:filter:)`) is added to the collections reader and its protocol. Plays history has its own model and storage (PlaysHistory.swift:4-12, PlaysHistoryStorage). Every collections fake must now implement it.
   - Better shape: a small plays-history reader reachable from the collections reader (like `list`/`smart`), or keep the read in PlaysHistoryStorage behind a sync read there.
   - Harm: medium.

6. **Tests/UpMusicDataTests/LibraryCollectionsFakes.swift:52-54** — Dead or misleading fake.
   - Problem: `plays` always throws `FakeLibraryCollectionsFailure`, which is the error the fake uses for "storage failing". No test uses it. Any future caller would see a fake storage failure instead of data.
   - Better shape: answer from state (e.g. `[]` or configurable entries), or `fatalError("not used")` if the protocol keeps it.
   - Harm: low.

7. **Sources/UpMusicDataStorage/PlaysHistoryStorage.swift:34-47** — Two entry points with different preconditions.
   - Problem: the empty-ids guard and the cancellation checks stay in the async wrapper. The extracted static `plays(ids:filter:db:)`, used by the sync menu path, has no empty guard.
   - Better shape: move the `ids.isEmpty` guard into the static function.
   - Harm: low.

8. **MenuReads.swift:46-49** — Hidden dependency on storage ordering.
   - Problem: "oldest entry decides" is written as `plays.last(where:)`. It silently relies on `entriesSQL` ending with `ORDER BY h.began_at DESC` (PlaysHistoryStorage.swift:171). Nothing names or states that dependency.
   - Better shape: make the order explicit (sort by `beganAt`, or name a helper such as `oldestFirst`).
   - Harm: medium.

9. **MenuReads.swift:46-48** — Small duplication inside `menuLibrary`.
   - Problem: `.last(where: { $0.membershipID != nil })?.membershipID` checks the property twice.
   - Problem: `reader.list.library(of:)` is called in both switch branches (lines 44 and 48).
   - Better shape: let the switch produce a `TrackID?` and call `library(of:)` once, e.g. `plays.reversed().lazy.compactMap(\.membershipID).first`.
   - Harm: low.

10. **MenuReads.swift:11-14 and 45** — Misleading type, and a mode enum (the shape is fixed by plan 3.3, so the plan owns this item).
    - Problem: `MenuLibrarySource.plays([Int64], …)` takes an ordered array, but the order is thrown away (`Set(ids)`). The result order comes from SQL.
    - Problem: the `.track`/`.plays` enum switches between two unrelated reads in one function. The `.track` branch duplicates `LibraryCollections.library(of:)` (LibraryCollections.swift:128-130).
    - Better shape: take a `Set<Int64>`, or two functions.
    - Harm: low.

11. **MenuReads.swift:45-48** — Reused storage read does work nobody uses.
    - Problem: `PlaysHistoryStorage.entries` runs a label query for every entry with a membership (PlaysHistoryStorage.swift:93) and checks cancellation per row. The menu read uses only `membershipID`, and does it synchronously on the main thread. The library is then fetched again with a second query, although the SQL already resolved it (`row["library"]`).
    - Better shape: a narrower storage function that returns membership and library, sharing the WHERE/ORDER parts of `entriesSQL`.
    - Harm: low.

12. **MenuReads.swift:57-60** — Roundabout code.
    - Problem: `compactMap` with `guard … return nil` is used as a filter followed by a map.
    - Better shape: `.filter { $0.kind == .playlist }.map { MenuPlaylist(id: $0.id, name: $0.name) }`.
    - Harm: low.

13. **MenuReads.swift (whole file)** — File organized by caller instead of owner.
    - Problem: one file extends two different models (`LibraryTrackList`, `LibraryCollections`). Sibling code organizes by owner: `LibraryTrackList+Groups.swift`, `LibraryCollections+Playlists.swift`.
    - Better shape: `LibraryTrackList+Menu.swift` and `LibraryCollections+Menu.swift`, with the types next to them.
    - Harm: low.

14. **Sources/UpMusicData/ModelRead.swift:3-46** — Duplicated code (`ModelCommand` already existed; the overlap is now exact).
    - Problem: after the refactor, `ModelRead` and `ModelCommand` are the same shape: two `run` overloads plus a private `failure`. They differ only in the list of errors passed through unchanged.
    - Better shape: one type taking a pass-through predicate, or a shared helper.
    - Harm: medium.

15. **Tests/UpMusicDataTests/MenuReadTests.swift:101-106** — Copy-pasted setup.
    - Problem: the private `menuCollections()` hand-builds `LibraryCollections(.init(…, mark: { _ in return }))`. That is now the 7th copy: SmartTranslationSupport.swift:99-101, LibraryCollectionsPlaylistTests.swift:25-27, LibraryCollectionsSmartTests.swift:25-27, LibraryCollectionsTests.swift:23-24, LibraryCollectionsFileValuesTests.swift:18, LyricsOperationsSupport.swift:74, LyricsReadTests.swift:325.
    - Problem: it also differs from the sibling `LibraryTrackListFixture.model()` (line 30-33): `FakeFileSystem()` here versus `FakeFileSystem.forReading()` there.
    - Better shape: a shared `collectionsModel()` on `LibraryTrackListFixture` next to `model()`.
    - Harm: medium.

16. **MenuReadTests.swift:86-98** — Test in the wrong suite.
    - Problem: `locationsQueryWithoutSortIsInPathOrderEachTrackOnce` tests the async `LibraryTrackList.orderedTrackIDs`, not a menu read.
    - Better shape: move it to LibraryTrackListTests, which already has `.locations` tests (line 119), or to the list-statement tests.
    - Harm: medium.

17. **MenuReadTests.swift:75-84** — Copy-pasted setup; test placement.
    - Problem: the test hand-builds `LibraryTrackList(errors:storage:FakeListStorage…)`. LibraryTrackListTests.swift:35-49 already has that fake-based suite with its own failing-storage tests (lines 182-199).
    - Better shape: put it there (or add `menuTracks` to that suite's read list) and reuse its `list`/`storage`.
    - Harm: low.

18. **Tests/UpMusicDataTests/LibraryTrackListFixture.swift:77-83 versus LibraryTrackListCollectionTests.swift:10-15 (pre-existing private helper)** — Duplicate helper, made visible by this change.
    - Problem: `LibraryTrackListFixture` now has a shared `collection(_:_:_:rule:)` and also a private overload `collection(_:kind:rule:)` with the same INSERT.
    - Similar inserts: LibraryTrackListMatchingTests.swift:16-23 and MusicSearchStorageFixture.swift:99.
    - Better shape: remove the private overload and use the shared one.
    - Harm: low.

19. **LibraryTrackListFixture.swift:85-92 versus SmartTranslationSupport.swift:79-82 (pre-existing)** — Duplicate helper.
    - Problem: the newly shared `play(_:at:cue:counted:)` has the same INSERT as `SmartTranslationLibrary.play`. Raw `plays_history` inserts are also spread across about 15 test files.
    - Better shape: a single test-support insert.
    - Harm: low.

20. **LibraryTrackListFixture.swift:77, used at MenuReadTests.swift:58 and 69** — Inconsistent sibling helpers.
    - Problem: `collection` is not `@discardableResult` while `play` and `track` next to it are, which forces `_ =` at call sites.
    - Better shape: mark it `@discardableResult`.
    - Harm: low.

21. **Tests/UpMusicDataTests/ModelReadTests.swift** — Coverage gap.
    - Problem: the new sync `ModelRead.run` has no unit test of its own for errors passed through unchanged (CancellationError, LyricsReadError). It is covered only indirectly by one menu test.
    - Better shape: run the same three ModelRead tests over both overloads.
    - Harm: low.

Three most important:
- **Item 1:** `menuTracks` duplicates `ListEntry.query` and the `orderedTrackIDs` reader call instead of adding a sync path to `ListEntry`.
- **Item 3 together with item 4:** the sync and async storage reads have identical bodies. Their names differ between layers (`readMenu` in storage, an overloaded `read` in the data layer). The async-only overload made closures ambiguous, which forced edits to ModelReadTests.
- **Item 5 together with item 8:** a plays-history read is added to the collections reader and protocol, and "oldest decides" depends silently on that SQL's `ORDER BY began_at DESC` through `last(where:)`.
