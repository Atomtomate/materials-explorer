# Materials Explorer

**Create realistic materials and 3D scenes.** The [design database](desk/materials/studio/concepts/README.md) groups concepts by visual problem and links practical solutions to the [studies](desk/materials/studio/scenes/studies/README.md) that test them.

Compare results in your browser. The [local MCP server](desk/materials/studio/concepts/README.md#design-briefs-over-mcp) lets LLMs find techniques, edit designs and render variations.

**[Get the editor](#get-the-editor)** · [Try a scene (ZIP)](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Scenes-and-Light.zip) · [Artwork (ZIP)](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Star-Glass.zip)

<p>
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/star-glass-still.webp">
  <img src="docs/star-glass.webp" width="100%" alt="A divider slides across the Star Glass observatory, revealing the same brass instrument and atlas in morning sunlight and midnight lamplight.">
</picture>
</p>

Unzip and open **The Star Glass.html**. Choose **Midnight → Compare** and drag the divider.

**Wrist cuff** · Saddle → Forest leather

<img src="desk/materials/studio/library/plates/cuff-864c550d7991b5668cf1.webp" width="49%" alt="Brass wrist gauge on a saddle brown leather cuff"> <img src="desk/materials/studio/library/plates/cuff-06a89fa3ec5c96a4b9a0.webp" width="49%" alt="The same gauge on a forest green leather cuff">

**Volume dial** · Print → Physical shading

<img src="desk/materials/studio/patterns/plates/print-copper-window-5.webp" width="49%" alt="Volume dial with flat bands of printed copper colour"> <img src="desk/materials/studio/patterns/plates/physical-copper-window-5.webp" width="49%" alt="The same dial with light reflecting off the copper edges and gears">

## Get the editor

[Windows x64](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-x64.exe) · [Windows ARM64](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-arm64.exe) · [Mac (Apple silicon)](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-darwin-arm64.dmg) · [Linux x64](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-linux-x64.AppImage) · [Windows x64 offline ZIP](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Materials-Explorer-win32-x64.zip)

[Preview 3](https://github.com/Atomtomate/materials-explorer/releases/tag/v0.1.0-preview.3) is **unsigned**. Windows may show a warning and macOS may block the app. [Check your download](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/SHA256SUMS).

Choose **Open an example** to try the cuff or dial. Save your design with **Export → Save JSON**.

For new images, choose **Enable local rendering**. The built-in previews work offline without it.

<details>
<summary>Setup, examples and guides</summary>

- **Offline viewers** — [Scenes and Light](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Scenes-and-Light.zip) includes the Star Glass observatory, the Tide Gate harbour and 14 experiments with light. Extract the ZIP and open any HTML file in a desktop browser.
- **Without installing the editor** — Extract the [project ZIP](https://github.com/Atomtomate/materials-explorer/archive/refs/heads/main.zip) and open **index.html**. Keep the folders together. Select **Open an example → Open in editor** to change a finish.
- **Windows offline ZIP** — Extract to a short path and open **Start Materials Explorer.cmd**. The ZIP includes the renderer and full-resolution catalogue.
- **Local rendering** — Follow the [setup guide](docs/preview.md#install-the-editor). The app sets up Blender and uses a compatible GPU when available. Otherwise it uses the CPU.
- **Star Glass artwork** — Extract [Star-Glass.zip](https://github.com/Atomtomate/materials-explorer/releases/download/v0.1.0-preview.3/Star-Glass.zip) and open **Start here.html** for the paintings, art book, renders and Blender files.

[Six Constellate examples](examples/constellate/README.md) · [Instrument guide](desk/materials/studio/library/README.md) · [Object studies](desk/materials/studio/scenes/studies/README.md) · [Star Glass](desk/materials/studio/scenes/README.md) · [People and animals](desk/materials/studio/concepts/figures/README.md) · [Tide Gate](desk/materials/studio/scenes/tide_gate/README.md) · [Light in matter](desk/materials/studio/concepts/transport/README.md) · [Station 3A](output/nocturne/scene-trial/README.md)

[Build from source](docs/development.md) · [Automation](desk/materials/studio/concepts/README.md#design-briefs-over-mcp) · [Project status](desk/materials/studio/workstreams/PAUSE-2026-12-28.md)

</details>

[GPL-3.0-only](LICENSE) covers the code. [Artwork and third-party terms](THIRD_PARTY.md) · [Source notices](docs/SOURCES.md)
