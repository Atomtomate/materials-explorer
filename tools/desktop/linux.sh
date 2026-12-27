#!/usr/bin/env bash
set -euo pipefail
build="$PWD/.work/release"
mkdir "$build/AppDir"
cd "$build/AppDir"
cp -R ../app ./app
cat > AppRun <<'SH'
#!/bin/sh
root=$(dirname "$(readlink -f "$0")")
exec "$root/app/node" "$root/app/desk/materials/studio/composer/open.cjs" --home "$@"
SH
chmod +x AppRun app/node
cat > materials-explorer.desktop <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Materials Explorer
Exec=AppRun
Icon=materials-explorer
Categories=Graphics;3DGraphics;
Terminal=false
DESKTOP
cat > materials-explorer.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 42 42">
<rect width="42" height="42" rx="8" fill="#10191a"/>
<g fill="none" stroke="#efca8a"><circle cx="21" cy="21" r="15"/><circle cx="21" cy="21" r="2"/><path d="M21 1 24 18 41 21 24 24 21 41 18 24 1 21 18 18Z M9 9 15 15 M27 27 33 33 M9 33 15 27 M27 15 33 9"/></g></svg>
SVG
# AppImage desktops use a PNG for the file icon even when the app has an SVG.
app/node -e 'require("./app/desk/materials/studio/composer/node_modules/sharp")("materials-explorer.svg", {density: 144}).png().toFile("materials-explorer.png")'
ln -s materials-explorer.png .DirIcon
cd "$build"
asset=$(gh api repos/AppImage/appimagetool/releases/tags/continuous --jq '.assets[] | select(.name=="appimagetool-x86_64.AppImage") | .digest')
[[ "$asset" == sha256:* ]]
curl -fLsS https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage -o appimagetool
echo "${asset#sha256:}  appimagetool" | sha256sum --check
chmod +x appimagetool
ARCH=x86_64 ./appimagetool --appimage-extract-and-run AppDir dist/Materials-Explorer-linux-x64.AppImage
./dist/Materials-Explorer-linux-x64.AppImage --appimage-extract-and-run --check
