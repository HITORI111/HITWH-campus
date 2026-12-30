#!/bin/zsh
set -euo pipefail
cd "$(dirname "$0")"
if [[ -f tools/rebuild.py ]]; then
    python3 -B tools/rebuild.py
fi
./tools/prepare_engine.sh
app="$PWD/.engine/Godot.app"

# The project version is the canonical value in project.godot.  The source
# revision and dirty state are added at launch so every subsystem window can
# identify exactly which checkout it is showing, even when its agent has not
# read the repository documentation.
version="$(sed -n 's/^config\/version="\([^"]*\)"$/\1/p' game/project.godot | head -n 1)"
version="${version:-unknown}"
revision="$(git rev-parse --short HEAD 2>/dev/null || print package)"
state="clean"
if git rev-parse --is-inside-work-tree >/dev/null 2>&1 &&
   [[ -n "$(git status --porcelain --untracked-files=all 2>/dev/null)" ]]; then
    state="dirty"
fi
build_args=("--build-version=$version" "--build-revision=$revision" "--build-state=$state")
runtime_args=()
user_seen=0
for arg in "$@"; do
    if (( ! user_seen )) && [[ "$arg" == "--" ]]; then
        runtime_args+=("$arg" "${build_args[@]}")
        user_seen=1
    else
        runtime_args+=("$arg")
    fi
done
if (( ! user_seen )); then
    runtime_args+=("--" "${build_args[@]}")
fi
print "HITWH runtime v$version · source $revision · $state"

# Launch through LaunchServices for the interactive path.  Executing the
# binary directly from a terminal or Codex can leave the game window visible
# but behind the current app.  `open -n -W` creates the exact project instance,
# brings it to the front, and keeps this command attached until the game exits.
headless=0
for arg in "$@"; do
    case "$arg" in
        --headless|--check-only|--help|-h|--version) headless=1 ;;
    esac
done
if (( headless )); then
    exec "$app/Contents/MacOS/Godot" --path "$PWD/game" "${runtime_args[@]}"
fi

open -n -W -a "$app" --args --path "$PWD/game" "${runtime_args[@]}" &
launcher_pid=$!

# `open` can return before the project window is ready.  Re-activate the
# Godot application while it starts so a terminal or Codex session cannot
# reclaim focus between process creation and window creation.
for _ in {1..60}; do
    if ! kill -0 "$launcher_pid" 2>/dev/null; then
        break
    fi
    osascript -e 'tell application "Godot" to activate' >/dev/null 2>&1 || true
    sleep .1
done

wait "$launcher_pid"
