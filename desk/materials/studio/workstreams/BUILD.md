# Shared instrument implementation notes

[Roadmap](../ROADMAP.md) · [Integration](INTEGRATION.md)

These are the conventions for the first shared instrument. All paths below are relative to `desk/materials/studio`. Preserve the existing version 1 dial and cabinet as independent models. Keep outputs and temporary renders in the ignored `.work` folders until published.

## Files and ownership

- **C** owns `library/components/gauge.json` and `gauge.py`. Python function `gauge.build(values, mats)` returns a Blender empty with all gauge parts parented to it. The rear mount is the local origin. Body radius 20 mm, envelope up to 72 × 46 × 15 mm. The dial faces +Z, +Y is up. +X is right.
- **M** owns `library/materials/manifest.json`, `library/materials/stock.py`, `library/environments/manifest.json` and `library/environments/rig.py`. Python functions `stock.build(values)` and `rig.build(values, center, span)` accept the resolved values. The rig lights an object centred on a world XYZ point in mm with a horizontal camera span in mm. It may add atmosphere. The scene worker owns the camera, world reset, background geometry, colour management, Cycles settings and seed. Both imports run from the studio directory.
- **D and scene resolution** own `library/dimensions/catalog.json`, `library/scenes/engine.js` (classic script global `Instrument` and CommonJS), host JSON, generated browser data and tests. Named host IDs are `control`, `cuff`, `cabinet`. Host fixtures all reference `nocturne.gauge@1` through the frame `mount.back`. Validate versions, bindings, transforms and locks. No Python input is a user-provided file path.
- **Scene integration** owns `library/scenes/worker.py`, `hosts.py`, render queue, baked examples, package verification and service adapters. **Editor** lives at `library/index.html` with its own UI files. Connect the editor to Studio and the Workshop. Do not mix the legacy hashes with new specifications.

## Public fields

The model is `nocturne.scene@1`. Its resolved flat values are shared by JavaScript, the CLI, MCP and Python. Document lengths are millimetres. Angles are degrees. The worker receives fully resolved values with no inheritance sentinels. First choices below are the defaults unless specified. The main preview is the layered cuff. Host changes preserve gauge identity and settings.

| Key | Type or choices | Initial value |
| --- | --- | --- |
| `scene.host` | cuff, control, cabinet | cuff |
| `scene.view` | full, gauge, movement | full |
| `scene.yawDeg` | integer −30 to 30 | 10 on the cuff, otherwise 0 |
| `scene.tiltDeg` | integer −30 to 30 | −18 on the cuff, otherwise 0 |
| `gauge.reading` | integer 0 to 100 percent | 65 |
| `gauge.construction` | integer 1 to 5 | 5 |
| `gauge.ornament` | sparse, dense | dense |
| `gauge.label` | 0 to 12 characters | VOLUME |
| `presentation.style` | physical, print | physical |
| `materials.alloy` | brass, copper, nickel | brass |
| `materials.wear` | 0 to 1, step 0.01 | 0.5 |
| `materials.roughness` | 0.05 to 0.95, step 0.005 | 0.225 |
| `materials.leather` | saddle, forest, oxblood | saddle |
| `materials.leatherRoughness` | 0.10 to 0.95, step 0.01 | 0.58 |
| `gauge.alloy`, `gauge.wear`, `gauge.roughness` | matching material field or null to inherit | null |
| `environment.id` | bench, parlour, platform | bench |
| `light.azimuthDeg` | −180 to 180, integer, 0 to the right, +90 up | from environment |
| `light.elevationDeg` | −80 to 90, integer, 0 grazing, +90 in front | from environment |
| `light.power` | 0.1 to 3, step 0.05, multiplier | from environment |
| `light.sizeMm` | 5 to 300, integer | from environment |
| `light.kelvin` | 2000 to 9000, step 100 | from environment |
| `light.fill` | 0 to 1, step 0.01 | from environment |
| `medium.density` | 0 to 1, step 0.01, normalized | from environment |

The seven environment overrides use null to inherit independently. Environment records in `library/environments/manifest.json` are an array of objects with `id`, `version`, `name`, `reference` (an image ID or null), and `values` (the seven exact dotted keys). Save resolved lighting values, environment version and reference ID in the receipt. Extra recipe metadata may describe the meaning of the physical units.

`stock.build(values)` returns named Blender materials for the gauge, host and hardware. Required keys are `housing`, `face`, `pointer`, `cover`, `movement`, `steel`, `shadow`, `ivory`, `jewel`, `leather`, `leatherEdge`, `thread`, `hardware`, `wood` and `ground`. Use the resolved `gauge.*` alloy, roughness and wear on the instrument. Use the shared `materials.*` values on host hardware. Physical and illustrated shading preserve geometry.

## Placement and camera

The [host records](../library/scenes/hosts.json) specify an orthographic frame in mm, nominal output in pixels and a default pose for each host. At zero yaw and tilt the lens faces the dial along −Z. Positive yaw views it from the right and positive tilt from above. Apply the fixed roll about the local camera axis last. Use `Instrument.hostChanges(id)` for a framed host change. Patching the host alone preserves manually authored angles. Every crop uses the same lights, placed relative to the full frame. Do not recalculate them relative to the crop.

The cabinet adapter maps drawing point (600, 432, 0) to the origin and uses six drawing units per mm. All three inputs have one instrument socket with no extra local rotation, scale or translation. Lighting settings are independent overrides of the active environment. The camera, instance graph, versioned materials, environment, seed and output are derived and checked on import.

## Integration API

The JavaScript engine supplies `catalog`, `schema`, `keys`, `parse`, `create(values={},locks=[])`, `canonical(spec)`, `resolve(spec)`, `patch(spec,changes)`, `locks(spec,keys)`, `samples(spec,key)`, `sweep(spec,axes)`, `diff(a,b)`, `recipe(name,changes)`, `link(spec)` and `fromHash(hash)` with the same conventions as [the cabinet model](../composer/design.js). Errors carry `issue` with code, path and message. Resolve returns at least `{spec, values, sources, instances, environment}`. The worker renders from the validated resolved scene, never the untrusted input. Render settings remain separate from composition. Preview and final use a two-to-one frame, with a 96 × 48 control proof. The first rendering run uses the existing seed 23.
