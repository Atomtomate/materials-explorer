# Materials Explorer

Explore the Star Glass observatory, try finishes on a cabinet or wrist gauge and save a design you can edit later. The editor runs in your browser.

**[Download the latest project ZIP](https://github.com/Atomtomate/materials-explorer/archive/refs/heads/main.zip)** · [Desktop installers](#desktop-installers) · [Six editable examples](examples/constellate/README.md)

![Morning light on the Star Glass, brass lamp and open atlas](desk/materials/studio/scenes/atelier/0615-off.webp)

## Try it without installing

1. Extract the **project ZIP** and open **index.html**. Keep the folders together.
2. Choose **Scenes** and move the clock from first light to midnight. Choose **Compare** and drag the divider to see what the lamp changes.
3. Return home and choose **Open an example**. Switch the wrist gauge from brass to nickel, then choose **Open in editor**. Use **Export → Save JSON** to keep your version.

The previews work offline. For interactive 3D views, use a browser with WebGL 2.

## Desktop installers

**[Preview 2 is being tested on GitHub Actions](https://github.com/Atomtomate/materials-explorer/actions/runs/52181636841).** Use the project ZIP above for the new scenes. The installers below are from [Preview 1](https://github.com/Atomtomate/materials-explorer/releases/tag/v0.1.0-preview.1).

| Computer | Download |
| --- | --- |
| Windows with an Intel or AMD processor | [Windows x64 installer](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.1/Materials-Explorer-win32-x64.exe) |
| Windows on Arm | [Windows ARM64 installer](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.1/Materials-Explorer-win32-arm64.exe) |
| Mac with Apple silicon | [Mac disk image](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.1/Materials-Explorer-darwin-arm64.dmg) |
| Linux x64 | [AppImage](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.1/Materials-Explorer-linux-x64.AppImage) |

**Unsigned preview.** Windows may show a SmartScreen warning and macOS may block the app. Check the [SHA-256 checksums](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.1/SHA256SUMS) before opening a download.

Open the installer or app. On macOS, drag the app into Applications. On Linux, mark the AppImage as executable. Choose **Enable local rendering** and confirm the one-time download. The app checks the renderer and makes a test image. You can then render offline without installing Blender separately.

## Explore the project

- [The Star Glass](desk/materials/studio/scenes/README.md) shows the paintings, two versions of the room and 36 lighting settings. See how the [glass, lamp and atlas](desk/materials/studio/scenes/studies/README.md) were made.
- **Scene placement** lets you put a signal panel on oak or a railway railing. Save the position, camera and lighting with the design.
- **Concepts** explains techniques such as roughness with side-by-side comparisons. Follow an example into the editor to try it yourself.

[Instrument guide](desk/materials/studio/library/README.md) · [Automation](desk/materials/studio/concepts/README.md#design-briefs-over-mcp) · [Build from source](docs/development.md) · [Station 3A study](output/nocturne/scene-trial/README.md)

Project code is licensed under the [GNU GPL version 3 only](LICENSE). Artwork, fonts and other materials retain their [existing terms](THIRD_PARTY.md). See [source and redistribution notices](docs/SOURCES.md).
