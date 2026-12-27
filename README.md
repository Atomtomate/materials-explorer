# Materials Explorer

Try finishes on a cabinet, wrist gauge or signal panel. Change the light, compare two versions and save a design you can edit later.

**[Desktop downloads](https://github.com/Atomtomate/materials-explorer/releases)** · [Source ZIP](https://github.com/Atomtomate/materials-explorer/archive/refs/heads/main.zip) · [Getting started](docs/getting-started.html)

![Brass gauge and signal lamp on the Station 3A panel](output/nocturne/Station-panel.webp)

## Try it now

1. Extract the ZIP and open **index.html**. Keep the folders together.
2. Choose **Open an example** and switch the wrist gauge from brass to nickel.
3. Choose **Open in editor** to adjust the finish, then **Export → Save JSON** to keep your design.

The previews work offline. For interactive 3D, use a browser with WebGL 2.

## Render a new image

In a desktop release, open **Materials Explorer**, choose **Enable local rendering** and confirm the download. When the test image finishes, you can render offline. No separate Blender installation is needed.

Installer builds target Windows x64 and ARM64, Apple silicon Macs and x64 Linux. Preview installers are unsigned. Windows may show a SmartScreen warning and macOS may block the app. Check the release checksums before opening a file, or use the [source setup](docs/development.md).

## Explore further

Open [Scenes → The Star Glass](desk/materials/studio/scenes/index.html) and move the clock through a day in the observatory. [Compare dawn with midnight](desk/materials/studio/scenes/index.html#time=00:00&ref=06:15,auto) or [isolate the reading lamp](desk/materials/studio/scenes/index.html#time=00:00&ref=00:00,off&view=atlas). Slide the [first-light painting](desk/materials/studio/scenes/index.html#time=06:15&ref=06:15,auto&match=paintings) over the room. The [Mood study](desk/materials/studio/scenes/README.md) includes both 3D interpretations at all 36 lighting states and three illustrations for offline comparison.

Pick a part in the [painted room](desk/materials/studio/scenes/inventory/index.html#item=star-glass&edition=atelier) or [compare the finishes on the lamp](desk/materials/studio/scenes/inventory/index.html#item=reading-lamp&method=roughness). The [object studies](desk/materials/studio/scenes/studies/README.md) show how to build a glass instrument, an articulated lamp and a bound book. Each study keeps the intermediate renders and explains which changes helped.

[Place an instrument in a scene](index.html#placements). Try Station 3A on an [oak bench](desk/materials/studio/library/index.html?place=station&support=bench) or a [railway railing](desk/materials/studio/library/index.html?place=station&support=rail&light=platform), or put a [wrist cuff on the bench](desk/materials/studio/library/index.html?place=cuff&support=bench). **Save JSON** keeps the instrument, fit, camera and lighting together for the [editor or an agent](desk/materials/studio/library/AGENTS-API.md#reusable-scene-placement).

Open the [Concepts library](desk/materials/studio/concepts/index.html) to find a technique by the change you want to see. Try [roughness](desk/materials/studio/concepts/index.html#concept=roughness), drag the divider across the gauge and follow the link to the wrist cuff. Each concept includes a prompt you can reuse in a brief.

You can also [connect the library over MCP](desk/materials/studio/concepts/README.md#design-briefs-over-mcp). Describe the problem in your own words and a connected agent can combine techniques and check them against the controls in a saved design.

[Design library](desk/materials/studio/library/browse.html) · [Cabinet guide](desk/materials/studio/composer/guide.html) · [Instrument guide](desk/materials/studio/library/README.md) · [Six examples](examples/constellate/README.md)

[Station 3A study](output/nocturne/scene-trial/README.md) · [Cuff on oak](output/nocturne/bench-study/index.html) · [Replay a frame](desk/materials/studio/library/trial/README.md#cuff-on-oak)

[Development and automation](docs/development.md) · [Sources and licences](THIRD_PARTY.md)

Materials Explorer code is licensed under the [GNU GPL version 3 only](LICENSE). Artwork, fonts and other third-party materials retain their existing terms. [Source and redistribution notices](docs/SOURCES.md)
