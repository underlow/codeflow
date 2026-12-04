#!/bin/sh
# Open my last Claude response in revdiff, annotate it, hand the notes back to the same prompt.
#
# Bound to a chord in ~/.config/agterm/keymap.conf and in ~/.config/rex/codeflow.lua. Both run it
# detached with a small PATH and nobody reading stdio, so the PATH is widened here and progress goes
# to the log instead of a terminal. Which pane it came from, and everything else terminal-specific,
# goes through term-bridge.py beside the parent directory.
#
# Which transcript to read comes from save-transcript-path.py, the Stop hook beside this script.
# Without it there is nothing to open.
set -eu

PATH=$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin
export PATH

# Everything below can be set in a config file instead of edited here, so one machine's quirks never
# become a change to the script. A setting takes effect on the next press; a keymap line would need a
# reload first, which is a trap when the chord keeps working with the old value and says nothing.
CONFIG=${AGTERM_ANNOTATE_CONFIG:-$HOME/.config/agterm-annotate/config}
if [ -r "$CONFIG" ]; then
    # shellcheck source=/dev/null
    . "$CONFIG"
fi

PYTHON=${PYTHON:-python3}
# Binary names to try, in order. A local build under its own name belongs in the config file rather
# than here: AGTERM_ANNOTATE_REVDIFF_NAMES="my-revdiff revdiff".
REVDIFF_NAMES=${AGTERM_ANNOTATE_REVDIFF_NAMES:-revdiff}
# An absolute path, because the overlay runs its command under the app's GUI PATH, which has neither
# Homebrew nor ~/.local/bin. A bare name there exits 127 and the overlay flashes shut.
if [ -z "${REVDIFF:-}" ]; then
    for candidate in $REVDIFF_NAMES; do
        found=$(command -v "$candidate" 2>/dev/null || true)
        if [ -n "$found" ]; then
            REVDIFF=$found
            break
        fi
    done
fi
REVDIFF=${REVDIFF:-}
CACHE_DIR=${AGTERM_ANNOTATE_DIR:-$HOME/.cache/agterm-annotate}
LOG=${AGTERM_ANNOTATE_LOG:-/tmp/agterm-annotate.log}
# 1 sends the Return for you, so quitting revdiff is the whole interaction. Set here rather than in the
# keymap line: a keymap change needs a reload to take effect, and this script is read fresh every run.
SUBMIT=${AGTERM_ANNOTATE_SUBMIT:-1}
# 1 pastes the notes at the prompt; 0 types a one-line pointer to the file instead. Pasting needs the
# clipboard, which is saved and put back around the paste.
INLINE=${AGTERM_ANNOTATE_INLINE:-1}
# Flags handed to revdiff. Wrapping is on because a reply is prose, not code, and --wrap-indent keeps a
# wrapped bullet from reading as a new one. Add --tree-width=1 to shrink the side panel; there is no
# flag to collapse it outright.
REVDIFF_FLAGS=${AGTERM_ANNOTATE_REVDIFF_FLAGS:---wrap --wrap-indent=2}
# How far back to gather. 1 is everything Claude said since your last prompt; 2 adds the exchange
# before it, and so on. Each reply becomes a section of the file revdiff opens.
PROMPTS_BACK=${AGTERM_ANNOTATE_PROMPTS:-1}

exec >>"$LOG" 2>&1

# Resolve through symlinks, so the helpers are found beside the real script rather than beside
# whatever name it was installed under.
here=$("$PYTHON" -c 'import os, sys; print(os.path.dirname(os.path.realpath(sys.argv[1])))' "$0")
render=$here/annotate-render.py
extract=$here/annotate-extract.py
bridge() { "$PYTHON" "$here/../term-bridge.py" "$@"; }

notify() {
    bridge notify "$1" --title "Annotate response" >/dev/null 2>&1 || true
}

# The pane's name in caches and logs: agterm session + pane, or the Rex block.
if ! key=$(bridge key); then
    echo "--- $(date '+%F %T') not started from agterm or Rex"
    exit 1
fi
echo "--- $(date '+%F %T') pane=$key terminal=$(bridge kind)"
echo "revdiff=$REVDIFF"

# Not every build has these, and an unknown flag makes the overlay flash shut with a usage error
# instead of opening, so ask the binary rather than assume. One --help, not one per flag. Skipped when
# the flags were overridden, because an explicit set is a deliberate one.
#   --no-tree  hides the side panel, which a single reply has no use for
#   --preview  opens in rendered markdown; the toggle switches to source to place annotations
if [ -z "${AGTERM_ANNOTATE_REVDIFF_FLAGS:-}" ] && [ -x "$REVDIFF" ]; then
    revdiff_help=$("$REVDIFF" --help 2>&1 || true)
    for probe in --no-tree --preview; do
        case $revdiff_help in
        *"$probe"*) REVDIFF_FLAGS="$REVDIFF_FLAGS $probe" ;;
        esac
    done
fi

if [ ! -x "$REVDIFF" ]; then
    echo "revdiff not found on PATH; set REVDIFF to its absolute path"
    notify "revdiff is not on the PATH this script sees. Set REVDIFF in it."
    exit 1
fi

pointer=$CACHE_DIR/$key.json
if [ ! -s "$pointer" ]; then
    echo "no pointer at $pointer"
    notify "This pane has no Claude transcript on record yet. It registers when Claude finishes a reply."
    exit 0
fi

work=${TMPDIR:-/tmp}/agterm-annotate/$key
mkdir -p "$work"

# One run per pane. mkdir is atomic, so a second press while revdiff is still open is dropped instead
# of stacking another overlay on the same session.
if ! mkdir "$work/lock" 2>/dev/null; then
    echo "already open for this pane, ignoring"
    exit 0
fi
trap 'rmdir "$work/lock" 2>/dev/null || true' EXIT INT TERM

# The session name goes in every reply's filename, because revdiff prints the path across the top and
# lists them in its tree. A stale or foreign answer is then obvious on sight.
# And whether anything is running in the pane: a pane whose agent has exited would hand the notes to
# a shell -- every quoted line starts with "> ", which a shell reads as a redirect and acts on.
name=$(bridge name 2>/dev/null | sed 's/[^A-Za-z0-9]\{1,\}/-/g; s/^-//; s/-$//' | cut -c1-40) || name=""
pane_busy=$(bridge busy 2>/dev/null) || pane_busy=""
[ -n "$pane_busy" ] || pane_busy=unknown

# Read the replies out of the transcript now, rather than trusting whatever the hook last copied. The
# hook only fires when a turn ends, so its copy goes stale as soon as it misses one.
replies=$("$PYTHON" "$extract" "$pointer" "$work" "${name:-replies}" "$PROMPTS_BACK") || replies=""
if [ -z "$replies" ]; then
    echo "no replies found through $pointer"
    notify "No answer to annotate in this pane yet."
    exit 0
fi
echo "resolved name=${name:-?} file=$(basename "$replies")"

# One file. revdiff builds its sidebar from a markdown file's headings, so each reply is a section and
# the contents can name them in words, running oldest first from the prompt that started it.
: >"$work/notes.raw"

{
    printf '# Annotate the replies\n\n'
    printf 'Session **%s**, every reply since your last prompt.\n\n' "${name:-this pane}"
    cat <<'EOF'
The sidebar lists them oldest first, starting with what you asked. A note can land on an earlier reply as easily as on the one
that was on screen.

Put a note on any line you do not follow or disagree with. Quit when you are done and the notes go
back to the prompt in the session behind this overlay.

Quitting without a note sends nothing.
EOF
} >"$work/description.md"

# Esc quits the main view, the same keys file Annotate uses; Rex closes the overlay only when
# revdiff exits.
rc=0
# shellcheck disable=SC2086 # REVDIFF_FLAGS is a list of flags
bridge overlay --size 95 -- "$REVDIFF" $REVDIFF_FLAGS --keys="$HOME/.config/agterm/annotate-pane.keys" \
    --only="$replies" -o "$work/notes.raw" --description-file="$work/description.md" || rc=$?
echo "revdiff exit=$rc"
if [ "$rc" -ne 0 ] && [ "$rc" -ne 10 ]; then
    notify "Could not open revdiff (exit $rc). See $LOG."
    exit 0
fi

# Quitting without marking anything is a normal outcome, so it stays silent. A banner here would raise
# the session's unseen badge and make you clear a red dot for a non-event.
if ! "$PYTHON" "$render" "$work" "$work/notes.raw" "$work/notes.md"; then
    echo "no annotations"
    exit 0
fi

# A bracketed paste lands multi-line text at the prompt without submitting it. agterm can only paste
# into the session's main pane (exit 3 otherwise); there the pointer is typed instead.
# Nothing is typed into a pane whose agent has gone. The notes stay on disk instead.
if [ "$pane_busy" = "no" ]; then
    echo "nothing running in the pane; not sending"
    notify "No agent running in this pane, so the notes were not sent. They are in $work/notes.md."
    exit 0
fi

pasted=0
if [ "$INLINE" = "1" ]; then
    if bridge paste <"$work/notes.md"; then
        pasted=1
        echo "pasted the notes inline"
    else
        echo "paste failed or not possible here, using the pointer instead"
    fi
fi

if [ "$pasted" -eq 0 ]; then
    ask="Read $work/notes.md and address every note in it. Each note quotes the lines of the replies I marked."
    printf '%s' "$ask" | bridge type
fi

if [ "$SUBMIT" = "1" ]; then
    # The paste returns once the terminal has run it, but the program on the other side of the pty
    # is still reading those bytes. A Return sent immediately can land before a long paste has
    # been ingested and submit half a message, so give it a moment to settle first.
    [ "$pasted" -eq 1 ] && sleep "${AGTERM_ANNOTATE_SETTLE:-0.4}"
    bridge enter
    echo "submitted"
fi

# A blind Return is not safe: the agent's TUI decides what Enter does from its own focus, and an
# artifact or attachment chip can take it instead of the input, dropping the pasted text. Nothing here
# can see that focus, so keep a fixed recovery copy rather than pretend it cannot happen.
cp "$work/notes.md" "$CACHE_DIR/last-notes.md" 2>/dev/null || true
echo "sent, notes at $work/notes.md (copy: $CACHE_DIR/last-notes.md)"
