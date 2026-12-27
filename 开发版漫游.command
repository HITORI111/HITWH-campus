#!/bin/zsh
cd "$(dirname "$0")"
./tools/prepare_engine.sh
exec "$PWD/.engine/Godot.app/Contents/MacOS/Godot" --path "$PWD/game" "$@"
