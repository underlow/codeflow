Audit of `git diff 8f720bcb 4976f8c4` in upmusic. I read all 4 touched files at 4976f8c4 and diffed the model against `master:Packages/UpMusicLibrary/Sources/UpMusicLibrary/CueSheetModel.swift`.

Context so these are not reported as problems: dropping every comment is required by lint (the `no_comments` rule). `try!` became `do`/`catch preconditionFailure`, and `targets(for:)` was pulled out, most likely to satisfy lint. Those match sibling code. `CueAlbumValues` and `cueLineValues` are correctly reused, not copied again.

Paths: model = `Packages/UpMusicData/Sources/UpMusicData/CueSheetModel.swift`; tests = `Packages/UpMusicData/Tests/UpMusicDataTests/{CueSheetModelTests.swift, CueSheetModelTests+Hints.swift, ConvertedSheetTests.swift}`.

1. **CueSheetModel.swift:159-171** — duplication, harm **high**.
   - Problem: this is the third copy of the same block. It picks General built-in fields, renumbers `id` from 1, compiles with `compileStoredSchema` under a made-up name, and calls `preconditionFailure` on error. The other two copies are `AlbumInputs.swift:16-31` and `ListenFields.swift:22-33` (which returns nil instead, so it is also inconsistent).
   - Better: one helper in `SchemaSupport.swift`, e.g. `compiledBuiltInSubset(keys:name:)`, used by all three.

2. **CueSheetModel.swift:19-29** (`SheetField.schemaKey`) — duplicated magic strings, harm **medium**.
   - Problem: the literals `"albumArtist"`, `"date"`, `"genre"`, `"composer"` repeat the keys of `BuiltInSchemas.albumArtist` and `BuiltInSchemas.date` (`SchemaModel.swift:42,48`) and of the General list (`:64,66`). The same switch mixes them with `SchemaField.albumKey/titleKey/artistKey`.
   - Better: use `BuiltInSchemas.albumArtist.key` and `BuiltInSchemas.date.key`; give genre and composer named fields or constants next to the others.

3. **CueSheetModel.swift:95-99, 185-189, 209-212, 219-222, 298-304** — one rule held in five places, harm **medium**.
   - Problem: five switches each spell out the same three groups: album-level (album, albumArtist), own line (title, artist), placed (date, genre, composer).
   - Better: a `SheetField.placement` enum property that each site switches on.

4. **CueSheetModel.swift:109-111** — dead code, harm **medium**.
   - Problem: `init(syntax:resolved:encoding:)` has no caller in the layer, its tests, or the shell, and had none at master either. It was carried over and made internal.
   - Better: delete it.

5. **CueSheetModel.swift:186, 210** — magic value / mode flag, harm **low**.
   - Problem: `-1` is used as a dictionary key meaning "album level" inside `[Int: [String]]` targets.
   - Better: an enum target (`.album` / `.track(index)`) or a separate album value.

6. **CueSheetModel.swift:94 vs 236-238, and 139-141** — small duplicate wrappers, harm **low**.
   - Problem: `own(_:_:)` repeats `projection.own[i][field.line] ?? []`, which `Projection.values` already computes. `values(_:of:)` is a one-line pass-through to `projection.values`.
   - Better: keep one accessor on `Projection`.

7. **CueSheetModel.swift:125** — production-dead code, harm **low**.
   - Problem: `track(number:audioPath:)` is now internal and only the tests call it; the shell uses `tracks(audioPath:)`.
   - Better: have the tests index `tracks(audioPath:)`, or move it into test support.

8. **CueSheetModel.swift:173-203, 253-285** — long functions doing several jobs, harm **low**.
   - Problem: `edit` validates values, builds targets, dispatches per field, checks encoding, applies the change and maps errors. `placedOperations` holds three placement strategies.
   - Better: split validation and application; give each placement case its own function.

9. **CueSheetModel.swift:264 vs `CueAlbumValues.swift:16`** — duplicated logic, harm **low**.
   - Problem: the command-to-`CueSheetField` match (`command.uppercased() == line.command`) is written twice, inverted.
   - Better: one `CueSheetField(command:)` lookup shared by both.

10. **CueSheetModel.swift:291** — magic value, harm **low**.
    - Problem: `.external(path: "")` is a dummy source used only to build a projection.
    - Better: a named constant, or a `Projection` init from the syntax alone.

11. **ConvertedSheetTests.swift:69-92** (`embedded`) — copied test support, harm **high**.
    - Problem: a hand-rolled FLAC builder (rebuilds the Vorbis-comment block over `base.flac`) that is byte-for-byte the code at `UpMusicAgentTests/AgentTagsTests.swift:1294-1311`. Near-copies exist in `UpMusicMetadataTests/LegacyEncodingTests.swift:55-68`, `TagWriterTests.swift:~122`, `SafeWritingTests.swift:~605`, `BudgetRegressionTests.swift:39`, `ReviewRegressionTests.swift:175` and `StatisticsWriterTests.swift:510`. It also has unnamed magic bytes: 4, 128, 42, 132, 255.
    - Better: add `ReadingFiles.flac(comments:in:)` next to `ReadingFiles.audio` in `ReadingTestSupport.swift`, with named constants.

12. **CueSheetModelTests+Hints.swift:8-14** (`audio(_:)`) — copied test support, harm **medium**.
    - Problem: it rebuilds a StoredFile with one xiph tag block from (key, value) pairs. The layer already has this as `TrackValues.audio(tags:)` (`TrackRecordsFake.swift:88`), and the same TagEntry shape again in `TaggedReads.set` (`ValuesAssemblySupport.swift:22-25`).
    - Better: use `TrackValues.audio(tags:)`.

13. **Text-surgery pattern repeated about 15 times** — copy-pasted test code, harm **medium**.
    - Problem: `.replacingOccurrences(of: "    TITLE \"X\"\n", with: "    TITLE \"X\"\n    REM …\n")` (insert a line after an anchor). Occurrences: `CueSheetModelTests.swift:36, 42, 68-69, 126, 161, 190-192, 329, 361, 370`; `+Hints.swift:19, 22-23, 39`.
    - Better: a helper such as `inserting(_ line:, after anchor:)`.

14. **CueSheetModelTests.swift:418-424** (`SheetFixture.result`) — weak failure handling, harm **medium**.
    - Problem: on an unexpected result it records an issue and returns `""`, so the test keeps going and produces follow-on failures.
    - Better: throw, or use `#require`, so the test stops at the real failure.

15. **CueSheetModelTests.swift:403** — repeated setup, harm **low**.
    - Problem: `SheetFixture.model` rewrites `a.wav` and `b.wav` on every call (several calls per test).
    - Better: create them once in `withSheet`.

16. **CueSheetModelTests.swift:409** — dead parameter, harm **low**.
    - Problem: the `in audio: String? = nil` parameter of `tracks(_:_:in:)` is never passed.
    - Better: remove it.

17. **CueSheetModelTests.swift:163-164, 180-181, 250; +Hints.swift:92, 99** — repeated block, harm **low**.
    - Problem: `fixture.tracks(m, [n])[0]` is the single-track idiom repeated. `+Hints.swift:25, 47` bypass the fixture with `#require(x.track(number:audioPath: FilePath(fixture.a)))`.
    - Better: one `fixture.track(m, n)`.

18. **CueSheetModelTests.swift:295-299** — duplicate setup, harm **low**.
    - Problem: it writes the audio and cue files by hand, repeating `SheetFixture.model` with a different encoding.
    - Better: let `model` take bytes or an encoding.

19. **CueSheetModelTests.swift:378** — useless setup, harm **low**.
    - Problem: `withSheet { _ in … }` creates a temporary directory the test never uses; it only calls the static `changes`.
    - Better: drop the wrapper.

20. **CueSheetModelTests.swift:397, 400** — vague names, harm **low**.
    - Problem: `SheetFixture` is a generic top-level name in a shared test target, and its property `a` is opaque.
    - Better: `CueSheetFixture` / `audioA` (or `audioPath`).

21. **CueSheetModelTests.swift:336** — magic value, harm **low**.
    - Problem: the padding math uses an unexplained `- 75`.
    - Better: a named constant derived from what it stands for.

22. **All 30 tests in the two CueSheetModelTests files** — naming inconsistency, harm **low**.
    - Problem: Swift Testing tests keep the XCTest `test…` prefix, unlike most layer suites (for example the new sibling `convertedSheetsTitleIsStoredAfterTheReread`).
    - Better: drop the prefix.

23. **ConvertedSheetTests.swift:28** — check that cannot fail meaningfully, harm **low/medium**.
    - Problem: `title(external) != ["愛"]` passes for any wrong value, including some unrelated failure.
    - Better: assert the exact Automatic reading.

24. **ConvertedSheetTests.swift:79** — fixture noise, harm **low**.
    - Problem: the ARTIST and ALBUM fields in the embedded FLAC are never asserted.
    - Better: keep only the CUESHEET field.

25. **ConvertedSheetTests.swift:33-36** — inconsistent with the rest of the file, harm **low**.
    - Problem: `guard case … else { Issue.record; return }` where the file otherwise uses `#require`.
    - Better: `#require` with a pattern-match helper.

26. **CueSheetModel.swift:39-41, 72** — glaring visibility issue, beyond pure quality; harm **high** if it stands.
    - Problem: `Edit.field/values/tracks` and `Change.tracks` were public in the old file and are now internal. The shell at master reads `edits[index].field` (`TagEditorModel.swift:1295`), so it will not compile when T20 builds it. The task required members the shell names to be public.
    - Better: make `Edit.field` public, and keep the members the old file had public.

The 3 most important:
- **#1:** the third copy of the "built-in General subset → compiled schema" block (with AlbumInputs and ListenFields); it belongs in one SchemaSupport helper.
- **#11:** the FLAC Vorbis-comment builder copied verbatim from AgentTagsTests (about 7 copies across the repo, none shared); it belongs in `ReadingFiles`.
- **#3:** the album / own / placed field classification repeated in five switches. #2 (schema-key literals duplicating `BuiltInSchemas`) and #12 (hints `audio` builder duplicating `TrackValues.audio(tags:)`) come right after. Separately, #26 is a real build break for T20.
