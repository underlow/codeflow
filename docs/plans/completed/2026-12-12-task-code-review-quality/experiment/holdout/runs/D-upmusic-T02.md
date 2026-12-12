# Review: UpMusic T02 (fdb0e9c8..c1e03255)

## Problems (by harm)

1. **Move's storage is wrapped in two places, by hand, instead of once.**
   `MovePlanner.swift:6-21` (`MoveReads`: `libraryRoots`, `memberTrackPaths`, `memberFiles` each `step { command.run { storage.… } }`),
   `FileDataMover.swift:7,12,23,28-30` (its own `command` plus its own `command.run { storage.libraryRoots() }` — the same read as `MoveReads.libraryRoots`, async),
   `Move.swift:34,49,83-87` (third `command.run` around `replaceRoot…`).
   The same job is already done in one shape in `SmartResults.swift:51-62` (`SmartCommandStorage`: a conformer of the storage protocol that runs every call through `ModelCommand`). Here, `storage` and `command` are carried side by side through `Move`, `MoveReads` and `FileDataMover`, and each new storage call must remember to wrap itself; a call that forgets goes unreported and nothing shows it.
   Better: one `MoveStoring` conformer that wraps every call in `command.run` (as `SmartCommandStorage`), built once in `Move.init` and passed everywhere; `FileDataMover`, `Move.replaceRoot` and the readers then take only `any MoveStoring`. `MoveReads` shrinks to the sync `step { … }` bridge (or goes away if the bridge stays at the call sites as before).

2. **`MoveReads` lives in the wrong file and is wider than needed.** `MovePlanner.swift:6-21` holds a type that `MoveGroupsRun`, `MoveFileChecks`, `MoveRequestChecks` and `MovePlanning` also use; its `storage` and `command` are internal `let`s (`:7-8`) that no caller reads. `MovePlanner.reads` (`:26`) is internal only so `MoveRun` can take it from the planner (`MoveRun.swift:40` `planner.reads`), i.e. `MoveRun` gets a dependency by reaching through another part instead of at creation (architecture rule 11 spirit).
   Better: own file for the wrapper, private stored properties, and `MoveRun` given the reads in its `init` like `fileData`.

3. **`LyricsResultStore` gets the errors channel twice.** `LyricsModel.swift:29-30` passes `errors: inputs.errors` and `report: { errors.send($0) }`; `LyricsResultStore.swift:13,16-18` keeps both a `ModelCommand(errors:)` and a `report` closure that ends at the same `DatabaseErrors`. The tests build both too (`LyricsResultStoreTests.swift:22,49`, `LyricsOperationsSupport.swift:16,69-70`) and must keep them pointing to the same place by hand.
   Better: take `errors: DatabaseErrors` once and send `LyricsSavingProblem` through it, or take a `ModelCommand` and the report closure but not raw `errors`. Reason to keep: tests inspect `report` separately via `problems`; they could read the error stream instead.

4. **Same storage, two wrappers with different refusal rules, in one model.** `LyricsModel.swift:27` gives `LyricsReading` a `ModelRead` (passes `LyricsReadError` through unsent), `:29` gives `LyricsResultStore` a `ModelCommand` (does not know `LyricsReadError`), and the store uses it for reads (`LyricsResultStore.swift:29`, `:63`). Which wrapper a lyrics storage read goes through now depends on which part calls it; `ModelRead`/`ModelCommand` (`ModelRead.swift:3-43`) are two copies of the same catch-and-send with two exemption lists.
   Better: one wrapper with one exemption list. (`ModelRead.swift` is T01's; noted because this task chose the second wrapper for lyrics reads.)

5. **A catch that does the same as the code after it.** `LyricsResultStore.swift:75-80`: `do { _ = try command.run { … } } catch { return .writtenToFile(lrc) }; return .writtenToFile(lrc)`. Both paths return the same value; the `do/catch` only hides that the failure is ignored on purpose (it is sent inside `command.run`).
   Better: `_ = try? command.run { try storage.deleteFetchedLyrics(membershipID) }` then `return .writtenToFile(lrc)`, with the comment-free intent visible.

6. **Storage-failure-to-outcome rule repeated three times; refusal text twice.** `LyricsResultStore.swift:33-35`, `:65-67`, `:102-104` each `catch { return .failed("\(error)") }`; `"The track is no longer in the library."` at `:30` and `:101`. The rule "a storage failure becomes `.failed` with the sent error's text" (task's L-rule) is decided in three catches.
   Better: one private helper that runs a storage call through `command` and maps a thrown error to `.failed(text)`, and one constant for the refusal text.

7. **Test copies the shell's undo builder.** `MoveReplayTests.swift:83-90` (`replay(_:)`) rebuilds a reverse `MoveRequest` from a `MoveResult` — a reduced copy of `UpMusicShell/MoveStep.swift:47-75` (`MoveStep.Replay`): only the first group, no `companionOptions`, no `movesData`/`dataMoveFailed` handling. `MoveFailureTests.swift:95-98` repeats the members reversal (`recordedMembers.map { Paths(source: $0.target, target: $0.source) }`) inline. If `Replay` changes, these tests keep passing on the old rule.
   Reason to keep: the task requires the literal request in `MoveFailureTests` and states there is no layer undo builder (T17 pins `Replay` to it). Better for `MoveReplayTests`: name the helper as the fixed request shape it is (not "replay"), or share one test helper with `MoveFailureTests` so the reversal is written once.

8. **Tests rebuild Move's internal wiring, now including the wrapper.** `MoveRunFixture.swift:31-33` builds `MoveReads`, `MovePlanner`, `MoveRun`; `MoveRequestCheckTests.swift:10-13` builds `MoveReads` with a fresh `ModelCommand`; `MoveFakes.swift:145` builds a second `FileDataMover` with a second `ModelCommand` next to the one `Move` builds at `Move.swift:56`. Each copy of `Move.init`'s wiring must be updated when it changes (this task already had to touch all three).
   Better: once problem 1 is fixed, tests wrap the fake storage with the same wrapper type in one fixture helper; `MoveModel` exposes the `Move`'s own `FileDataMover` (or a factory used by both) instead of a parallel one.

9. **Two error channels in one fixture.** `FileWritesMoveTests.swift:81` builds `DatabaseErrors(databaseURL: URL(fileURLWithPath: "/test.sqlite"))` inline for `FileWrites`, `:84` passes a different `testDatabaseErrors()` to `Move`. The inline expression is a copy of `testDatabaseErrors()` (`ErrorStreamTestSupport.swift:15-17`), and the two models in one fixture report to different channels, unlike the app (`DataLayerWritingModels.swift:5-7` shares `errors`).
   Better: one `let errors = testDatabaseErrors()` passed to both.

10. **Fake failure knob's name does not say what it matches.** `MoveFakes.swift:69-70`: `failMemberRead(at path:after:)` stores under key `[path]` and `memberTrackPaths` (`:75`) fails only when the query set equals exactly `{path}`; a query containing the path plus others succeeds. `after successes` counts only reads with that exact set. Tests that use it (`MoveFailureTests.swift:13,26,41`) rely on this exact-set behaviour without saying so.
    Better: name it for the exact query (`failMemberRead(ofExactly:)`) or match by `paths.contains(path)`.

## Files read in full (at c1e03255)

Sources: `Move.swift`, `FileDataMover.swift`, `LyricsResultStore.swift`, `MovePlanner.swift`, `MoveRun.swift`, `MoveGroupsRun.swift`, `MoveFileChecks.swift` (first ~90 lines in full, rest via diff), `MoveRequestChecks.swift`, `MovePlanning.swift` (1-80), `LyricsModel.swift` (1-45), `ModelRead.swift`, `DatabaseStep.swift`; `DataLayerWritingModels.swift` via diff. Tests: full diff of all touched test files; `MoveFailureTests.swift`, `MoveReplayTests.swift` (new, whole), `FileWritesMoveTests.swift:60-95`, `MoveFakes.swift` key parts.

## Searched for

`ModelCommand` uses and other storage-wrapping types (found `SmartCommandStorage`, `PlaylistCommands`), `step(` helpers, `"no longer in the library"`, reversed recorded members / replay builders (found `MoveStep.Replay` in UpMusicShell), `testDatabaseErrors` and inline `DatabaseErrors(databaseURL:)` copies.

## Not covered

Remaining parts of `MoveFileChecks.swift`, `MovePlanning.swift` past line 80, and unchanged parts of the touched test files (`LyricsModelCommandTests`, `LyricsResultStoreTests`, `MoveTests`, `LRCLIBClientTests`, `LyricsTrackTests`, `MoveRunContentsTests`) were read only around the changes. Did not check whether `internal import UpMusicDataStorage` in `MoveGroupsRun.swift:3` is still needed after `storage` was removed.
