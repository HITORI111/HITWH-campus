#!/bin/zsh
set -eu
cd "$(dirname "$0")/.."
if [[ -x .engine/Godot.app/Contents/MacOS/Godot ]]; then exit 0; fi
work="$(mktemp -d /private/tmp/hitwh_godot.XXXXXX)"
trap 'rm -f -- "$work/Godot.zip"; rmdir "$work" 2>/dev/null || true' EXIT
curl -q -fsSL --retry 4 'https://github.com/godotengine/godot-builds/releases/download/4.8-stable/Godot_v4.8-stable_macos.arm64.zip' -o "$work/Godot.zip"
echo "dfeed8673bc0795672fd895cec7ec0b0a7fe11185b1bff75cfe9883af6f1868a  $work/Godot.zip" | shasum -a 256 -c -
mkdir -p .engine
ditto -x -k "$work/Godot.zip" .engine
