#!/bin/zsh
set -euo pipefail
cd "$(dirname "$0")/.."
version="$(sed -n 's/^config\/version="\([^"]*\)"$/\1/p' game/project.godot)"
[[ "$version" =~ '^[0-9]+\.[0-9]+(\.[0-9]+)?$' ]] || exit 2
out="${HITWH_PACKAGE_DIR:-$PWD/dist}"
[[ "$(uname -m)" = arm64 ]] || { echo "Use an Apple silicon Mac." >&2; exit 1; }
./tools/prepare_engine.sh
work="$(mktemp -d /private/tmp/hitwh_pkg.XXXXXX)"
bundle="$work/威海校园.app"
trap 'rm -rf -- "$work/Campus.iconset"; rmdir "$work" 2>/dev/null || true' EXIT
contents="$bundle/Contents"
res="$contents/Resources"
mkdir -p "$res" "$contents/MacOS" "$work/Campus.iconset" "$out"
/usr/bin/clang -arch arm64 -mmacosx-version-min=13.0 -O2 tools/start.c -o "$contents/MacOS/Weihai"
swift tools/icon.swift "$work/Campus.iconset"
iconutil --convert icns "$work/Campus.iconset" --output "$res/Campus.icns"
cat > "$contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Weihai</string>
<key>CFBundleIdentifier</key><string>local.hitwh.walk</string>
<key>CFBundleName</key><string>威海校园</string>
<key>CFBundleDisplayName</key><string>威海校园</string>
<key>LSMinimumSystemVersion</key><string>13.0</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleIconFile</key><string>Campus</string>
<key>CFBundleShortVersionString</key><string>$version</string>
<key>CFBundleVersion</key><string>$version</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
ditto .engine/Godot.app "$res/Godot.app"
mkdir "$res/game"
cp game/{campus.tscn,project.godot} "$res/game/"
# These float32 editing buffers are already represented in render.bin.
# rsync excludes them at the source so the bundle never needs a second copy.
rsync -a --exclude='*.uid' --exclude='.DS_Store' --exclude='*.tmp' --exclude='geometry.bin' \
    --exclude='terrain.bin' --exclude='trees.bin' game/scripts game/data "$res/game/"
cp docs/GODOT-{LICENSE,COPYRIGHT}.txt docs/NOTO-SANS-SC-LICENSE.txt "$res/"
cp docs/PLAY.md "$res/README.md"
codesign --force --sign - "$bundle"
codesign --verify --strict "$bundle"
if [[ -d "$out/威海校园.app" ]]; then mv "$out/威海校园.app" "$work/previous.app"; fi
if ! mv "$bundle" "$out/"; then
    [[ ! -d "$work/previous.app" ]] || mv "$work/previous.app" "$out/威海校园.app"
    exit 1
fi
