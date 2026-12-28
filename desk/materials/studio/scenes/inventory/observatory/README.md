# Observatory inventory

[Pick a part](../index.html#edition=observatory) · [Change the light](../../index.html) · [Browse the table](TABLE.md) · [Download item data](objects.csv) · [Download named parts](parts.csv)

The painted Observatory in Mood uses a single camera and 36 prints. For a first check, follow the blue recorder up to the glass at [first light](../../observatory/0615-off.webp). At midnight, compare the two charts with the lamp [off](../../observatory/0000-off.webp) and [on](../../observatory/0000-on.webp). Select a piece of glass by its outline. Use the table to find objects seen through it.

The [print record](../../observatory/index.json) identifies the Observatory as a separate build descended from [Atelier](../staged/README.md). A shared ID follows a design role between rooms. Names, coordinates, materials and ratings belong to the selected build. The [inventory record](manifest.json) ties the map to the exact source, packed file, geometry, camera and print set.

## What the entries count

The pack contains 3,645 meshes and curves, five assembly controls and one camera. Applying the first-light rig adds the sky plane and 58 light objects, including lights at zero power. All **3,710 names** have one owner. A curve can carry several splines. A material can describe several features.

There are **382 roles in 18 groups**. Of these, 337 own objects, 13 describe features on other surfaces, 30 describe effects and two record absent details. The missing features are the chart margin ticks and rear wall rails. The complete table includes both so a search by their original IDs still explains the difference.

Try [the left chart](../index.html#item=atlas-triangulation&edition=observatory) and [the spiral plate](../index.html#item=atlas-galaxy&edition=observatory). Each has a separate ink mesh and a link to the page underneath. In contrast, the [lamp lining](../index.html#item=lamp-lining&edition=observatory) uses the spun shade directly. These links let the inspector highlight a detail without counting its support twice.

Join the two CSV files by `id`. The item file gives each role, assessment, source and underlying evidence. The part file lists native objects with their parent, collection, phase, materials and component identifiers. The `materials` and `sharedWith` fields contain JSON arrays. Source paths start in [scenes](../../). A study part belongs to the version inside the packed room. Standalone object studies can advance separately.

- Use `parts` for ownership. Combine it with `sharedWith` when highlighting a feature carried by another surface. A shared carrier contributes to the count of its owner only.
- An effect can have a carrier or operate across the whole picture. Shadows, bloom and brushwork have no selectable surface of their own. An absent role has no score.
- Importance runs from 1 for background detail to 5 for a focal or functional subject. Detail and target range from 1 for a silhouette through 2 for shape and surface, 3 for an assembled object and 4 for close inspection to 5 for a verified reusable study. The assessments in [catalog.cjs](catalog.cjs) are provisional for this room.

## How the map works

[room.js](room.js) exports the same frozen object through CommonJS and `window.StarGlassObservatoryRoom`. Check version `nocturne.observatory-inventory@1` and the five fields in `identity` against the print record before applying the map. The scene, source digest, packed-file digest, geometry digest and piece count must agree.

The 1152 × 648 map traces the centre of each 2 × 2 block in the 2304 × 1296 frame. All 746,496 rays hit a surface. They identify 2,154 different objects. Blender independently checked 651 of these rays by traversing the scene. The map follows the first geometric surface. The brush pass can move an apparent edge. Thin, hidden or refracted details may have no sample. Three volume containers retain their bounds while their box faces are excluded from selection.

- `pick(x, y)` takes normalized coordinates measured from the top left. It returns an exact object name or `null`.
- `segments(names, callback)` visits the visible runs of one name or a set of names. The callback receives `x, y, length, name` in map pixels.
- Each entry in `items` gives its `owner` in `rows`. The `sample` field identifies a point on a visible surface. `bounds` can include parts of the object obscured by other geometry.

## Verify or regenerate

From Studio with the Composer dependencies installed, check the shipped edition offline. The check verifies the 36 image digests, frame metadata, page response, lamp pairs and generated files. It compares all browser and CommonJS picks with the decoded spans. The tests also exercise incorrect stage and light identities, a modified grid cell and a browser export collision.

```sh
node scenes/inventory/observatory/build.cjs check
node --test scenes/inventory/observatory/build.test.cjs
```

For a native replay, use the prepared Blender Python environment. Set `NOCTURNE_PYTHON` to its interpreter and `STAR_GLASS_CACHE` to the directory containing `prints/ch10/Room.blend` and `Room.json`. Include the prepared `bpy` directory in `PYTHONPATH` if it is outside Studio. The private stage checker also needs the original room stock and matching [chamber sources](../../chamber/README.md).

```sh
node scenes/inventory/observatory/build.cjs preview ch10
node scenes/inventory/observatory/build.cjs check ch10
node scenes/inventory/observatory/build.cjs publish ch10
```

Preview reopens the verified unlit pack, applies the authored 06:15 rig with the lamp off and repeats the geometry and contact checks. It traces and compares the camera rays without rendering or saving the room. Preview and its named check use `.work/observatory-supervision/observatory-audit/`. The `capture ch10` command writes only the native `capture.json` there and can run before ownership is assigned.

Publish requires the matching cached final frame records, source images, guide, controls and prints. It repeats the native capture, verifies ownership and checks the raw grid against both public readers before installing the table, CSV files, map and manifest here. Digests for structured records use compact JSON. Source and generated text digests use UTF-8 with LF line endings. The grid digest covers little-endian 16-bit object indices in row order, with zero reserved for a miss.
