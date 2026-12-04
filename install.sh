#!/bin/sh
set -eu

usage() {
  echo "Usage: ./install.sh [--target DIR] [--with-collab] [--force]" >&2
  exit 2
}

target=${HOME:?}
with_collab=false
force=false
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) [ "$#" -ge 2 ] || usage; target=$2; shift 2 ;;
    --with-collab) with_collab=true; shift ;;
    --force) force=true; shift ;;
    *) usage ;;
  esac
done

[ -d "$target" ] || { echo "Target does not exist: $target" >&2; exit 1; }
target=$(cd "$target" && pwd)
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

skills="flow project backlog architecture-review"
[ "$with_collab" = false ] || skills="$skills work-with-codex delegate-to-codex"

destination_for() { # platform skill
  if [ "$1" = claude ]; then echo "$target/.claude/skills/$2"; else echo "$target/.agents/skills/$2"; fi
}

# Refuse before changing anything if an installed skill would be replaced.
for skill in $skills; do
  for platform in claude codex; do
    [ -d "$source_dir/skills/$skill/$platform" ] || continue
    path=$(destination_for "$platform" "$skill")
    if { [ -e "$path" ] || [ -L "$path" ]; } && [ "$force" = false ]; then
      echo "Already exists: $path (use --force to replace)" >&2
      exit 1
    fi
  done
done

for skill in $skills; do
  for platform in claude codex; do
    [ -d "$source_dir/skills/$skill/$platform" ] || continue
    destination=$(destination_for "$platform" "$skill")
    rm -rf -- "$destination"
    mkdir -p "$destination"
    [ ! -d "$source_dir/skills/$skill/shared" ] || cp -R "$source_dir/skills/$skill/shared/." "$destination/"
    cp -R "$source_dir/skills/$skill/$platform/." "$destination/"
    find "$destination" -name __pycache__ -type d -prune -exec rm -rf {} +
    echo "Installed $destination"
  done
done

if [ "$with_collab" = true ]; then
  chmod +x "$target/.claude/skills/work-with-codex/scripts/collab.py"
  aliases=$target/.codex/collab/model-aliases.json
  if [ "$force" = true ] || [ ! -e "$aliases" ]; then
    mkdir -p "$(dirname -- "$aliases")"
    cp "$source_dir/skills/work-with-codex/model-aliases.json" "$aliases"
  fi
fi
