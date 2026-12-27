#!/usr/bin/env bash
set -euo pipefail
cd .work/release
bundle="image/Materials Explorer.app"
mkdir -p "$bundle/Contents/MacOS" "$bundle/Contents/Resources"
cp -R app "$bundle/Contents/Resources/app"
cat > "$bundle/Contents/MacOS/MaterialsExplorer" <<'SH'
#!/bin/sh
root="$(cd "$(dirname "$0")/../Resources/app" && pwd)"
exec "$root/node" "$root/desk/materials/studio/composer/open.cjs" --home "$@"
SH
chmod +x "$bundle/Contents/MacOS/MaterialsExplorer" "$bundle/Contents/Resources/app/node"
cat > "$bundle/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Materials Explorer</string>
<key>CFBundleIdentifier</key><string>com.atomtomate.materialsexplorer</string>
<key>CFBundleExecutable</key><string>MaterialsExplorer</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>${GITHUB_RUN_NUMBER:-1}</string>
</dict></plist>
PLIST
plutil -lint "$bundle/Contents/Info.plist"
if [[ -n "${APPLE_IDENTITY:-}" ]]; then
  cat > entitlements.plist <<'PLIST'
<plist version="1.0"><dict><key>com.apple.security.cs.allow-jit</key><true/></dict></plist>
PLIST
  find "$bundle/Contents/Resources/app" -type f \( -name '*.node' -o -name '*.dylib' \) -exec codesign --force --timestamp --options runtime -s "$APPLE_IDENTITY" '{}' \;
  codesign --force --timestamp --options runtime --entitlements entitlements.plist -s "$APPLE_IDENTITY" "$bundle/Contents/Resources/app/node"
  codesign --force --timestamp --options runtime -s "$APPLE_IDENTITY" "$bundle"
  codesign --verify --deep --strict "$bundle"
fi
"$bundle/Contents/MacOS/MaterialsExplorer" --check
ln -s /Applications image/Applications
dmg=dist/Materials-Explorer-darwin-arm64.dmg
for attempt in 1 2 3; do
  # A hosted runner can briefly hold the disk device after creation.
  candidate="candidate-$attempt.dmg"
  if hdiutil create -volname "Materials Explorer" -srcfolder image -format UDZO "$candidate" &&
      hdiutil verify "$candidate"; then
    cp "$candidate" "$dmg"
    break
  fi
  sleep "$((attempt * 5))"
done
test -s "$dmg"
if [[ -n "${APPLE_IDENTITY:-}" ]]; then
  codesign --timestamp -s "$APPLE_IDENTITY" "$dmg"
  xcrun notarytool submit "$dmg" --apple-id "$APPLE_ID" --password "$APPLE_PASSWORD" --team-id "$APPLE_TEAM" --wait
  xcrun stapler staple "$dmg"
fi
