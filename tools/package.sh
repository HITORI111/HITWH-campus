#!/bin/zsh
set -eu
cd "$(dirname "$0")/.."
work="$(mktemp -d /private/tmp/hitwh_pkg.XXXXXX)"
bundle="$work/威海校园.app"
contents="$bundle/Contents"
res="$contents/Resources"
mkdir -p "$res" "$contents/MacOS" "$work/Campus.iconset" dist
/usr/bin/clang -O2 tools/start.c -o "$contents/MacOS/Weihai"
swift tools/icon.swift "$work/Campus.iconset"
iconutil --convert icns "$work/Campus.iconset" --output "$res/Campus.icns"
cat > "$contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleExecutable</key><string>Weihai</string>
<key>CFBundleIdentifier</key><string>local.hitwh.walk</string>
<key>CFBundleName</key><string>威海校园</string>
<key>CFBundleDisplayName</key><string>威海校园</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleIconFile</key><string>Campus</string>
<key>CFBundleShortVersionString</key><string>0.7</string>
<key>CFBundleVersion</key><string>7</string>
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
cp docs/GODOT-{LICENSE,COPYRIGHT}.txt "$res/"
cp README.md "$res/"
codesign --force --sign - "$bundle"
codesign --verify --strict "$bundle"
if [[ -d dist/威海校园.app ]]; then mv dist/威海校园.app "$work/previous.app"; fi
mv "$bundle" dist/
