#!/bin/zsh
# Open Claude Recap in an overlay over the pane the command came from (agterm or Rex).
# The pane's transcript comes from the map the Claude status line keeps in /tmp/claude/panes.
set -eu
path=($HOME/.local/bin /opt/homebrew/bin /usr/local/bin $path)
bridge=(python3 "$HOME/.local/bin/term-bridge.py")
key=$($bridge key)
cwd=$($bridge cwd 2>/dev/null) || cwd=""
transcript=""
map="${PANE_MAP_DIR:-/tmp/claude/panes}/$key"
[[ -r $map ]] && transcript=$(head -n 1 "$map")
claude=${CLAUDE_BIN:-$(command -v claude || print -r -- "$HOME/.local/bin/claude")}
exec $bridge overlay --size 60 --bg '#2e3a2e' --env "CLAUDE_BIN=$claude" -- \
    /bin/zsh "$HOME/.config/agterm/scripts/claude-recap.zsh" "$cwd" "$transcript"
