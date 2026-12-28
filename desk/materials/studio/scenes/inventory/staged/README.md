# Atelier object inventory

Atelier stages its own crystal, almanac, furniture, room and lighting. Its atlas and reading lamp use the versions packed with that room. A shared ID links equivalent roles across rooms. Coordinates, picker masks and accepted study ratings belong to their original rooms.

To inspect this earlier painting, choose **Atelier** in [Room objects](../index.html#item=star-glass&edition=atelier) or request `edition=atelier`. A plain **Objects** link from Mood uses the current painting when its inventory is installed. A link specifying `edition`, `part`, `method` or `zoom` keeps its own selection.

The same native geometry supplies the render and the Atelier print. The brush pass follows a depth and normal guide and can move a visible outline slightly. The picker follows the underlying surface. The atlas diagrams, printed almanac and cup decoration are part of the scene and their entries identify their surfaces or curves.

The release contains `TABLE.md` for reading, `objects.csv` for the item list, `parts.csv` for every Blender object and `manifest.json` for verification. Each object has one owner. A curve can contain many splines. Shared rows identify their carriers, effects include procedural features and absent rows have no score. The rig count includes the sky plane and light objects even when their power is zero.

Use `id` to join the two CSV files. The `materials` and `sharedWith` fields are JSON arrays of exact names. For lamps, `name` identifies the Blender object and `lightData` identifies the light in the frame record. Parts inherit the assembly’s `componentId` and the nearest `jointId` in the parent chain. Sources start in `scenes/trial/` except for paths beginning with `studies/`, which start in `scenes/`. A Study row identifies a part imported from the lamp or atlas builder.

Importance runs from 1 for ambient detail to 5 for a focal subject. Detail and target run from 1 for a silhouette through 2 for a surfaced shape, 3 for a recognisable assembly, 4 for credible close-up construction and 5 for a verified reusable study. Ratings are provisional. Common items start with the original inventory’s baseline. Additions use the assessments in `catalog.cjs`.

## Pick a surface

The generated `room.js` always exports a map object through CommonJS or `window.StarGlassAtelierRoom`. Before overlaying the map, compare its `identity` with the Atelier print index. The scene, packed file digest, source digest, geometry digest and piece count must match.

- `pick(x, y)` accepts normalized coordinates from the top left and returns one exact object name or `null`. `segments(names, callback)` visits its visible runs as `callback(x, y, length, name)` in map pixels. The 832 × 468 grid samples the centre of each 2 × 2 block in the native 1664 × 936 frame.
- Each entry in `items` has an `owner` matching one row ID, the native `collection`, the semantic `group`, material names, a visible sample when available and projected bounds where defined. In `rows`, use the union of `parts` and `sharedWith` for highlighting. Only `parts` contributes to the object count.
- A ray stops at the first surface, including glass. Thin, occluded or refracted details may have no sample. The camera, assembly controls, light sources and volume-only containers have no selectable surface. Rays through gaps return `null`. Shadows, bloom and brush marks have no independent object ID.

## Reviews in the original and revised rooms

The [register](../register.js) assigns studies by object group. The reading lamp shares **Writing table** with the desk, magnifier and tea service, so only rows from `reading.py#lamp` belong to its study.

Atelier publishes separately. For the revised room, install the matching room frames and samples, inspection frames, surface map and assignments before setting `edition` in [reviews.json](../reviews.json). After updating the review, run `node scenes/inventory/build.cjs` from Studio, then repeat with `--check`.

If a declared review is incomplete or inconsistent, the [inventory query](../query.cjs) falls back to the original rows and scores. The [object API](../AGENTS-API.md) explains the fallback in `objects.filters` and returns `REVIEW_UNAVAILABLE` for requests that need the review. Unrelated Studio commands and a valid Atelier table remain available.

## Rebuild or check

The generator fingerprint includes the shared `inventory/register.js` and `inventory/picking.py`. Edits to either can trigger “Inventory sources changed” even when all installed prints still match.

From Studio, substitute the packed stage label for `NAME`. Preview and publish use the same Python environment and optional `STAR_GLASS_CACHE` location as the Atelier renderer. The read-only capture opens the verified model, applies the installed rig at 06:15 with the lamp automatically off and lists the objects. It never renders or saves the room.

```sh
node scenes/inventory/staged/build.cjs preview NAME
node scenes/inventory/staged/build.cjs check NAME
node scenes/inventory/staged/build.cjs publish NAME
node scenes/inventory/staged/build.cjs check
```

Preview and its named check use `.work/observatory-supervision/atelier-audit/NAME/`. Preview compares the surface grid with Blender scene traversal and checks all browser and CommonJS picks and spans against the native rays. Publish requires matching geometry, source and stage digests, the reference rig and all 36 installed Atelier frames. The unqualified check verifies the released files, surface grid and images without Blender or the private pack. If the rig changes, use the matching stage. Resolve new or ambiguous families in `table.cjs` and `catalog.cjs` before publishing.
