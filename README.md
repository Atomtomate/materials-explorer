# Materials Explorer

Materials Explorer is a browser-based design tool for exploring how materials and lighting work together. Use it to develop a consistent look across interface controls, objects and 3D scenes.

- **Design an object.** Try the same gauge on a leather cuff or a signal panel. Switch from brass to nickel and compare the finishes side by side.
- **Explore a scene.** Move from dawn to midnight in the observatory, or switch on a single harbour light and follow its reflection across the water.
- **Study the materials.** Use the [optical experiments](desk/materials/studio/concepts/transport/README.md) to see how light passes through glass, scatters in mist or reflects off a surface.

You can browse previews, edit designs and save them offline. Enable the optional local renderer to create a new image when there’s no matching preview.

**[Three offline viewers](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Scenes-and-Light.zip)** · [Windows x64 offline ZIP](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-x64.zip) · [All installers](#desktop-installers) · [Star Glass art and Blender scenes](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Star-Glass.zip) · [Project ZIP](https://github.com/Atomtomate/materials-explorer/archive/refs/heads/main.zip)

![Morning light on the Star Glass, brass lamp and open atlas](desk/materials/studio/scenes/atelier/0615-off.webp)

**On Windows x64**, extract the offline ZIP to a short path, open **Start Materials Explorer.cmd** and choose **Enable local rendering**. It includes the renderer and full-resolution catalog. Windows may show a SmartScreen warning for this unsigned preview. [Check the download](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/SHA256SUMS) before opening it.

## Try a scene without installing

Extract **Scenes-and-Light.zip** and open any of the three HTML files in a desktop browser. Each works on its own.

- [The Tide Gate](desk/materials/studio/scenes/tide_gate/README.md) opens a harbour at dawn. Choose night, select **Solo** and switch on the channel buoys. Watch their reflections in the water.
- [The Star Glass](desk/materials/studio/scenes/README.md) lets you compare five versions of the room at 36 lighting settings. Drag the divider over the glass or the atlas.
- [Light in matter](desk/materials/studio/concepts/transport/README.md) has 14 experiments. Start with the glowing bead and inspect how much light reaches the disc behind it.

## Edit a design without the renderer

1. Extract the [project ZIP](https://github.com/Atomtomate/materials-explorer/archive/refs/heads/main.zip) and open **index.html**. Keep the folders together.
2. Choose **Scenes** and move the clock from first light to midnight. Choose **Compare** and drag the divider to see how the light changes.
3. Return home and choose **Open an example**. Switch the wrist gauge from brass to nickel, then choose **Open in editor**. Use **Export → Save JSON** to keep your version.

Use **Ctrl+K** or **⌘K** to find objects, scenes and tools. The previews work offline. For interactive 3D views, use a browser with WebGL 2.

## Desktop installers

[Preview 3](https://github.com/Atomtomate/materials-explorer/releases/tag/v0.1.0-preview.3)

| Computer | Download |
| --- | --- |
| Windows with an Intel or AMD processor | [Windows x64 installer](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-x64.exe) |
| Windows on Arm | [Windows ARM64 installer](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-arm64.exe) |
| Mac with Apple silicon | [Mac disk image](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-darwin-arm64.dmg) |
| Linux x64 | [AppImage](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-linux-x64.AppImage) |

**Unsigned preview.** Windows may show a SmartScreen warning and macOS may block the app. Check the [SHA-256 checksums](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/SHA256SUMS) before opening a download.

Open the installer or app. On macOS, drag the app into Applications. On Linux, mark the AppImage as executable. Choose **Enable local rendering** and confirm the one-time download. The app checks the renderer and makes a test image. You can then render offline without installing Blender separately. The renderer uses a compatible GPU when available and falls back to the CPU.

## Star Glass artwork

[Download Star-Glass.zip (580 MB)](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Star-Glass.zip)

Extract the folder and open **Start here.html** for the original Atelier viewer, twelve paintings, the art book, full-size renders and three packed Blender scenes. The [six Constellate examples](examples/constellate/README.md) are also included in the editor.

## Explore the project

- [Object studies](desk/materials/studio/scenes/studies/README.md) show how the glass, lamp and atlas were made.
- **Scene placement** lets you put a signal panel on oak or a railway railing. Save the position, camera and lighting with the design.
- **Concepts** explains techniques such as roughness with side-by-side comparisons. Follow an example into the editor to try it yourself.

[Instrument guide](desk/materials/studio/library/README.md) · [Automation](desk/materials/studio/concepts/README.md#design-briefs-over-mcp) · [Build from source](docs/development.md) · [Station 3A study](output/nocturne/scene-trial/README.md)

[Project status and unfinished experiments](desk/materials/studio/workstreams/PAUSE-2026-12-28.md)

Project code is licensed under the [GNU GPL version 3 only](LICENSE). Artwork, fonts and other materials retain their [existing terms](THIRD_PARTY.md). See [source and redistribution notices](docs/SOURCES.md).
