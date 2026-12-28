#!/bin/zsh
set -e
cd "$(dirname "$0")"
if [[ ! -f tools/public_tree.py ]]; then
    python3 -B tools/rebuild.py
fi
./tools/prepare_engine.sh
exec "$PWD/.engine/Godot.app/Contents/MacOS/Godot" --path "$PWD/game" "$@"
