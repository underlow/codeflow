#!/bin/zsh
# Yazi over the pane the key was pressed in (agterm or Rex); Shift+Enter types the hovered path there.
# The overlay uses ~/.config/yazi-overlay, a copy of the Yazi config whose keymap adds Esc to quit and
# Shift+Enter to pick; the plugin writes the pick to $YAZI_PICK and quits, and the path is typed here.
set -eu
path=($HOME/.local/bin /opt/homebrew/bin /usr/local/bin $path)
bridge=(python3 "$HOME/.local/bin/term-bridge.py")
pick=$(mktemp "${TMPDIR:-/tmp}/yazi-pick.XXXXXX")
trap 'rm -f "$pick"' EXIT
yazi=$(command -v yazi) || { $bridge notify "yazi не найден" --title Yazi; exit 1; }
$bridge overlay --size 95 --env "YAZI_CONFIG_HOME=$HOME/.config/yazi-overlay" --env "YAZI_PICK=$pick" -- "$yazi" || true
chosen=$(head -n 1 "$pick")
[[ -n $chosen ]] || exit 0
printf '%s' "${(q)chosen}" | $bridge type
