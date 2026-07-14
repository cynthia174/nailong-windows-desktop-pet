#!/bin/zsh
set -euo pipefail

ROOT="${0:A:h:h}"
cd "$ROOT"
python3 "$ROOT/Scripts/slice-hd-sheet.py"
python3 "$ROOT/Scripts/slice-inbetweens.py"

FRAME_COUNT=$(find "$ROOT/Sources/NailongPet/Resources/laugh-hd" -type f -name '*.png' | wc -l | tr -d ' ')
if [[ "$FRAME_COUNT" != "17" ]]; then
  echo "Expected 17 laugh frames, found $FRAME_COUNT" >&2
  exit 1
fi

APP="$ROOT/dist/奶龙.app"
CONTENTS="$APP/Contents"
MACOS="$CONTENTS/MacOS"
RESOURCES="$CONTENTS/Resources"
mkdir -p "$MACOS" "$RESOURCES"
xcrun clang -fobjc-arc -O2 \
  -framework AppKit -framework QuartzCore \
  "$ROOT/Sources/NailongPet/main.m" \
  -o "$MACOS/NailongPet"
rm -rf "$RESOURCES/laugh" "$RESOURCES/laugh-hd"
rm -f "$RESOURCES/nailong.png"
cp -R "$ROOT/Sources/NailongPet/Resources/laugh-hd" "$RESOURCES/laugh-hd"

cat > "$CONTENTS/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleExecutable</key><string>NailongPet</string>
  <key>CFBundleIdentifier</key><string>local.codex.nailong-pet</string>
  <key>CFBundleName</key><string>奶龙</string>
  <key>CFBundleDisplayName</key><string>奶龙</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

echo "Built: $APP"
