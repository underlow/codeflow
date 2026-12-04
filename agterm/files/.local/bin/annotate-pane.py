#!/usr/bin/env python3
"""Annotate what the pane just printed and hand the notes back to it as an unsent paste.

Runs from an agterm keymap custom command or a Rex action (~/.config/rex/codeflow.lua). Everything
terminal-specific goes through term-bridge.py beside this script.

    text selected    -> that selection is what you annotate
    nothing selected -> the pane's last CAPTURE_LINES lines

The text goes into a scratch file, revdiff opens on it in a blocking overlay, and every annotation
comes back as the line it was attached to plus what was written about it. That pair is the whole
point: a note like "why this one?" is unreadable on its own once the pane has scrolled on.

The reply goes back as a bracketed paste, so a multi-line reply lands whole and unsent. In agterm
that path reads the clipboard and reaches only the session's main pane; from a split's right pane
or the scratch the notes stay on the clipboard instead. Rex pastes into any pane directly.

Usage: annotate-pane.py [--print]
    --print  write the reply to stdout instead of pasting it, for checking the formatting
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

# how much of the pane to offer when nothing is selected
CAPTURE_LINES = 50

OVERLAY_PERCENT = 100
OVERLAY_TINT = "#3a2c1e"
KEYS = Path.home() / ".config/agterm/annotate-pane.keys"

LOG = Path(os.environ.get("ANNOTATE_LOG") or (Path(tempfile.gettempdir()) / "agterm-annotate.log"))

# `## path:line (type)` and `## path:line-end (type)`, the record header revdiff writes. The path is
# non-greedy so a colon inside it cannot eat the line number
HEADER_RE = re.compile(r"^##\s+(?P<path>.+?):(?P<start>\d+)(?:-(?P<end>\d+))?\s+\((?P<kind>[^)]*)\)\s*$")
# the file-level form carries no line at all, so it quotes nothing
FILE_HEADER_RE = re.compile(r"^##\s+(?P<path>.+?)\s+\((?P<kind>[^)]*)\)\s*$")


def load_bridge():
    path = Path(__file__).resolve().with_name("term-bridge.py")
    spec = importlib.util.spec_from_file_location("term_bridge", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bridge = load_bridge()


def log(message: str) -> None:
    """Append a line to the run log; a keybinding has no stdout anyone reads."""
    try:
        with LOG.open("a") as fh:
            fh.write(f"{time.strftime('%F %T')}  {message}\n")
    except OSError:
        pass


def fail(message: str, term=None) -> None:
    """Report through the only channels a keybinding has, then exit."""
    log(message)
    print(f"annotate-pane: {message}", file=sys.stderr)
    if term:
        term.notify(message, "Annotate")
    sys.exit(1)


def find_revdiff() -> str:
    """Resolve revdiff absolutely: a keybinding gets the app's PATH, not a shell's."""
    for candidate in (os.environ.get("REVDIFF") or "", shutil.which("revdiff") or "",
                      "/opt/homebrew/bin/revdiff", str(Path.home() / "go/bin/revdiff")):
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    return ""


def captured(selection: str, pane: str) -> str:
    """Pick what gets reviewed: the selection when there is one, else the pane text.

    Whitespace does not count as a selection - a stray drag leaves one, and reviewing it would show
    an empty buffer instead of the screen you meant.

    The pane's trailing newline is dropped so revdiff does not open on an empty last line; `--lines`
    has already trimmed blank grid rows server-side. Newlines ONLY - a bare rstrip would eat trailing
    spaces off the last line of a prompt or an ASCII layout, changing what is annotated. A selection
    is taken exactly as made, and leading blanks stay: dropping them would shift every line number a
    note comes back with.
    """
    if selection.strip():
        return selection
    return "\n".join(pane.splitlines()).rstrip("\n")


def parse_annotations(text: str) -> list[tuple[int, int, str]]:
    """Read revdiff's output into (start, end, note) triples, 0 for file-level.

    A body line beginning with `## ` arrives space-prefixed, revdiff's own guard against a comment
    being read as the next record; that space is taken back off here.
    """
    found: list[tuple[int, int, str]] = []
    start = end = 0
    body: list[str] = []
    open_record = False

    def flush() -> None:
        note = "\n".join(body).strip()
        if open_record and note:
            found.append((start, end, note))

    for line in text.splitlines():
        header = HEADER_RE.match(line)
        if not header and line.startswith("## "):
            header = FILE_HEADER_RE.match(line)
        if header:
            flush()
            groups = header.groupdict()
            start = int(groups.get("start") or 0)
            end = int(groups.get("end") or 0) or start
            body, open_record = [], True
            continue
        if open_record:
            body.append(line[1:] if line.startswith(" ## ") else line)
    flush()
    return found


def reply_text(lines: list[str], annotations: list[tuple[int, int, str]]) -> str:
    """Render each annotation as the line it hangs on, quoted, then the note.

    Line numbers are 1-based into the captured text. One out of range quotes nothing rather than
    dropping the note: a question is still worth asking without its referent.
    """
    blocks = []
    for start, end, note in annotations:
        quoted = [f"> {lines[n - 1]}" for n in range(start, end + 1) if 1 <= n <= len(lines)]
        blocks.append("\n".join(quoted + ["", note]) if quoted else note)
    return "\n\n".join(blocks)


def main(argv: list[str]) -> int:
    """Capture, review, and paste the notes back into the pane."""
    try:
        term = bridge.detect()
    except bridge.BridgeError as err:
        fail(str(err))
    revdiff = find_revdiff()
    if not revdiff:
        fail("revdiff not found: set REVDIFF to its full path", term)

    selection = term.selection()
    try:
        pane, err = term.text(CAPTURE_LINES), ""
    except bridge.BridgeError as error:
        pane, err = "", str(error)
    if err and not selection.strip():
        fail(f"could not read the pane: {err}", term)
    text = captured(selection, pane)
    if not text.strip():
        fail("nothing to annotate: no selection and the pane read empty", term)

    room = Path(tempfile.mkdtemp(prefix="agterm-annotate-"))
    src, out = room / "session.txt", room / "notes.md"
    src.write_text(text)
    try:
        command = [revdiff, f"--keys={KEYS}", f"--only={src}", "-o", str(out),
                   "--exit-code-on-annotations", "--wrap"]
        try:
            code = term.overlay(command, size=OVERLAY_PERCENT, bg=OVERLAY_TINT)
        except bridge.BridgeError as error:
            fail(str(error), term)
        if code not in (0, 10):
            fail(f"revdiff exited {code}", term)
        if code == 0 or not out.exists():
            log("quit without annotations")
            return 0
        annotations = parse_annotations(out.read_text())
    finally:
        shutil.rmtree(room, ignore_errors=True)

    if not annotations:
        return 0
    reply = reply_text(text.splitlines(), annotations)
    if "--print" in argv:
        print(reply)
        return 0
    try:
        term.paste(reply, clipboard_fallback=True)
    except bridge.BridgeError as error:
        fail(f"could not deliver the notes: {error}", term)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
