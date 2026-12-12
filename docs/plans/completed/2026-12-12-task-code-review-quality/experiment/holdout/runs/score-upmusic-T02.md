# Score: upmusic T02 (layer failures in results)

Reference: `reference-upmusic-T02.md`, 24 kept items (R1-R24) before scoring. No new valid items were found, so the reference is unchanged.

## Run D

1. Move storage wrapped by hand in `MoveReads`, `FileDataMover`, `Move.replaceRoot`; `storage` + `command` carried side by side; `SmartCommandStorage` pattern: hit R1.
2. `MoveReads` in the planner's file, internal `storage`/`command`: hit R3, R4. The `planner.reads` part (MoveRun reaching through the planner) is a rejected item (A1#4 / A2#6).
3. `LyricsResultStore` gets the errors channel twice (`errors:` and `report:`): hit R6.
4. Lyrics storage goes through `ModelRead` in `LyricsReading` and `ModelCommand` in the store, two exemption lists: false. The `ModelRead`/`ModelCommand` duplication is T01's code (outside this change); the store's calls (`membership`, `fetchedLyrics`, `deleteFetchedLyrics`, `store`) never throw `LyricsReadError` (thrown only in `LyricsReader.swift`), so the different lists have no effect here, and the task requires the T01 command wrapper. The injection-style difference is R7, which this finding does not raise.
5. `do/catch` at `LyricsResultStore.swift:75-80` returns the same value from both paths: hit R11.
6. `catch { return .failed("\(error)") }` three times; refusal text twice: hit R9, R10.
7. Test reverse-request builders (`MoveReplayTests.replay`, `MoveFailureTests:95-98`) copy `MoveStep.Replay`: hit R15.
8. Tests rebuild Move's internal wiring (`MoveRunFixture`, `MoveRequestCheckTests`, second `FileDataMover` in `MoveFakes`): hit R13.
9. Two error channels in `FileWritesMoveTests` fixture, inline copy of `testDatabaseErrors()`: hit R20.
10. `failMemberRead(at:after:)` matches the exact set `[path]`: hit R12.

## Run F

1. One rule written three ways (`MoveReads`, `FileDataMover`, `replaceRoot`), three holders of `storage` + `command`, `SmartCommandStorage` pattern: hit R1.
2. `MoveReads` in the wrong file, internal members: hit R3, R4. The `planner.reads` part is a rejected item (A1#4 / A2#6).
3. Failure text built two ways (`MoveRun.describe` vs `"\(error)"`): hit R8.
4. Catch that does nothing at `LyricsResultStore.swift:75-80`: hit R11.
5. "The track is no longer in the library." written twice: hit R10.
6. Dependency injected different ways (store builds its own `ModelCommand`, others get it injected); store gets the error sink twice: hit R6, R7.
7. `failMemberRead` exact-set key, `after:` count tied to planner reads, several knob shapes: hit R12. (Cited lines in `MoveFailureTests.swift` such as `:271` do not exist at c1e03255; the file has 129 lines. The described call is at `:41`.)
8. Tests rebuild Move's wiring; `MoveFailureTests` mixes `run.model.move` and `run.run`: hit R13, R14. (Line numbers in `MoveFailureTests` wrong, as in 7.)
9. Two error sinks in the `FileWritesMoveTests` fixture; inline literal repeats `testDatabaseErrors()`: hit R20.
10. Test `replay(_:)` differs from `MoveStep.Replay`; third reverse request inline in `MoveFailureTests`: hit R15. (Line numbers `MoveReplayTests:501-509`, `MoveFailureTests:325-328` wrong; actual `:83-90` and `:95-98`.)
11. `withShelf` used by old tests, new tests call `Shelf()` directly: hit R21.
12. `LyricsModelCommandTests` checks the fake's leftover armed failure instead of recorded calls: hit R22.
13. Local `queries` shadows the helper `queries(in:path:)` in `LRCLIBClientTests`: hit R24.
14. Property `text` in `MoveFailureTests` (actually `:8`, cited `:238`) has an unclear name: false. A private constant in a failure suite used as `.checkFailed(text)` and `.database(text: text)`; reads clearly at every use; taste.

## Summary

| Report | Kept items hit (of 24) | New, valid | False | Rejected-item findings |
|---|---|---|---|---|
| D | 11 (R1, R3, R4, R6, R9, R10, R11, R12, R13, R15, R20) | 0 | 1 (D4) | 0 (part of D2) |
| F | 16 (R1, R3, R4, R6, R7, R8, R10, R11, R12, R13, R14, R15, R20, R21, R22, R24) | 0 | 1 (F14) | 0 (part of F2) |

Against the grown reference (still 24 items, no additions): D 11/24, F 16/24.
