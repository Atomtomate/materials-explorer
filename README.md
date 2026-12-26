# Materials Explorer

Design a material, fit it to an object and compare the result under different lights. A person or an agent can save the same editable design as JSON and reproduce its settings later. Native renders work on their own.

![A gauge and signal lamp mounted on the Station 3A panel](output/nocturne/Station-panel.webp)

## Try it offline

Download or clone this repository, extract it if needed and open **[index.html](index.html)** in a modern browser. Keep the directory structure intact. The local previews, design editors and examples work without installing anything. For the interactive 3D views, use a browser with WebGL 2.

| What you want to do | Where to start |
| --- | --- |
| Change one setting and see the difference | [Six editable Constellate examples](examples/constellate/README.md) |
| Find a finish, component, recipe or control | [Design library](desk/materials/studio/library/browse.html) |
| Change wood, metal, roughness and wear | [Cabinet surfaces](desk/materials/studio/index.html?panel=surfaces) |
| Move a light or inspect a contact shadow | [Lighting workshop](desk/materials/index.html#moving) · [Moving drawer pull](desk/materials/studio/reflections/contact.html) |
| Reuse one gauge on different objects | [Instrument editor](desk/materials/studio/library/index.html) · [3D mechanism](desk/materials/studio/library/mechanism/index.html) |
| Compare the same panel on a bench and a railing | [Station 3A study](output/nocturne/scene-trial/README.md) |

The [Constellate examples](examples/constellate/) include a music cabinet, wrist cuff and volume dial. For example, switch the cuff to nickel. Only the gauge changes, while the buckles retain their locked brass finish. The gallery opens that design in its editor and offers the same JSON for download.

## Use the command line

With Node.js 22 or newer and pnpm, run these commands from the repository root.

```sh
cd desk/materials/studio
pnpm --dir composer install --frozen-lockfile
node composer/cli.cjs validate ../../../examples/constellate/cuff-nickel.json
node composer/cli.cjs resolve ../../../examples/constellate/cuff-nickel.json
```

[Instrument and station commands](desk/materials/studio/library/AGENTS-API.md) · [Cabinet commands](desk/materials/studio/composer/AGENT-API.md) · [Volume dial commands](desk/materials/studio/patterns/README.md)

The CLI, local HTTP service and MCP server share the same validation, overrides and locks. The earlier volume dial has its own CLI. To render combinations beyond the bundled views, follow the [Blender setup](desk/materials/studio/composer/RENDERER.md). The [placement study](desk/materials/studio/library/trial/README.md) is a separate experiment. It shows two authored settings and includes an optional comparison with external image editing.

## Development

Run `node tools/check-release.cjs` from the repository root for offline file and example checks. After installing the dependencies, run `pnpm --dir desk/materials/studio/composer test` for the regression suite. The [verification guide](desk/materials/studio/composer/README.md#verification) also covers the browser and renderer checks.

[Roadmap](desk/materials/studio/ROADMAP.md) · [Workstreams](desk/materials/studio/workstreams/README.md) · [Third-party sources and licences](THIRD_PARTY.md)

Third-party assets retain their recorded terms. No project-wide licence has been selected.
