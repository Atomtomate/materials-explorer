# Observatory · Object commands

[Inspect the scene](index.html) · [All scores](README.md) · [Mood commands](../README.md#agent-handoff) · [Why these three studies](../../workstreams/OBSERVATORY.md)

The scene is `nocturne.star-glass@1`. Its lighting document is `nocturne.room@1`. The time, lamp and locks leave object identity and review history unchanged. By default, `quantity`, `source`, `parts` and `evidence` describe the original build. Use `revisedParts`, `sharedSurface` and `reason` to inspect the reviewed construction. For the [Atelier stage](#query-the-atelier-stage), select `edition:"atelier"` inside `objects`.

## Find an item

Run in PowerShell from `desk/materials/studio`. The Studio CLI, local HTTP endpoint and MCP commands share this interface.

~~~powershell
'{"model":"nocturne.room@1","objects":{"minImportance":4,"underTarget":true,"limit":10}}' | node composer/cli.cjs catalog -
'{"model":"nocturne.room@1","objects":{"id":"atlas"}}' | node composer/cli.cjs catalog -
'{"model":"nocturne.room@1","objects":{"part":"Sheet.001"}}' | node composer/cli.cjs catalog -
~~~

The first call finds important items that could still benefit from work. The second returns the atlas with its source, evidence, original part names and direct inspection link. The third follows a single exact name from Blender back to its row. Use `objects: {}` for the first page. Preserve the filters and pass the returned `nextOffset` as `offset` until it is null.

When an accepted study changes a component’s name or function, its list and detail results include `revisedIdentity` with `name` and `role`. Use these for the revised room and keep the same `id`. The top-level `name`, `role`, `quantity`, `source` and `evidence` describe the original component. Without `revisedIdentity`, both rooms use the original name and role. The revised parts CSV identifies each owner by its revised name.

| Field | Meaning |
| --- | --- |
| `id` | One stable row ID, e.g. `reading-lamp`. Supply it alone to inspect that item or add a guide lookup. |
| `guide` | With one study-linked `id`, choose `recipe`, `index` or `section`. Keep list filters separate. |
| `section` | Required only with `guide:"section"`. Copy the exact topic ID from the investigation index. |
| `ids` | A selection of IDs to combine with other list filters. |
| `q` | Case-insensitive substring in an ID, either version’s name or role, or an original Blender name. |
| `group` | Exact group from `catalog({model}).objects.groups`. |
| `part` | One exact Blender name in the original build, including any numeric suffix. |
| `revisedPart` | One exact name in the revised build. Available when the paired frames have been published. |
| `minImportance`, `maxDetail` | Integer 1–5. Detail filters use the latest independently verified score. |
| `underTarget` | True selects entries with verified detail below the target. False selects those at or above target. |
| `reviewed` | True selects accepted rows. An investigation in progress cannot increase the score. |
| `offset`, `limit` | Start at zero. The default page contains 12 entries and the maximum is 50. |

## Query the Atelier stage

When installed, `catalog({model}).objects.atelier` lists the stage’s own `fields`, `groups`, `statuses` and `count`. Match its `geometrySHA256` to `resolve({spec}).atelier.geometrySHA256` before using a frame. Omitting `edition` keeps the original register, even when Mood opens on Atelier.

~~~powershell
'{"model":"nocturne.room@1","objects":{"edition":"atelier","status":"Study","limit":10}}' | node composer/cli.cjs catalog -
'{"model":"nocturne.room@1","objects":{"edition":"atelier","part":"Delphinium transfer"}}' | node composer/cli.cjs catalog -
'{"model":"nocturne.room@1","objects":{"edition":"atelier","id":"cup-transfer"}}' | node composer/cli.cjs catalog -
~~~

Keep `edition` on each page. The same `ids`, `q`, `group`, `offset` and `limit` rules apply to the staged rows. An exact `part` selects its sole owner. Each row gives the number of owned `objects` and a link such as [cup-transfer](index.html#item=cup-transfer&edition=atelier). With one `id`, `parts` lists the owned names and `sharedWith` lists surfaces owned by other rows. A `Shared` row uses only those surfaces. An `Absent` row has no parts or scores.

Atelier returns `provisional:true`. Score filters use the stage’s own `importance`, `detail` and `target` and exclude absent rows. The original register retains its guides, revised part mapping and accepted reviews. Omit `edition` to use `guide`, `section`, `revisedPart` or `reviewed`.

## Inspect the three designs

~~~js
const {execute} = require('./composer/operations.cjs')
const model = 'nocturne.room@1'
const ids = ['star-glass','reading-lamp','atlas']
const {items} = execute('catalog', {model,objects:{ids}})
const records = items.map(({id}) => execute('catalog', {model,objects:{id}}))
const night = execute('new', {model,values:{'mood.time':'00:00','mood.lamp':'off'}})
const lit = execute('patch', {spec:night, changes:{'mood.lamp':'on'}})
const comparison = execute('diff', {a:night,b:lit})
~~~

`detail` records the original assessment. `verified` is the current score. `target` describes what is worth building for this view. The study path, when present, is relative to the `scenes` directory. The [review register](reviews.json) records the findings and decisions. The [original records](objects.json) retain the names used in the unchanged reference scene.

## Choose how much to read

1. **Takeaway.** Inspect `{id:'atlas'}` for the short design lesson in `takeaway` and the existing item record. Lists include the lesson on the three study roots when available. Inspecting a component such as `atlas-bookmark` gives the same lesson with that component's own evidence. Browsing, search and single-item queries read neither study document.
2. **Recipe.** Add `guide:'recipe'` to get the working instructions from `AGENT-GUIDE.md`. The response contains Markdown in `text`. Use this when building or adapting the design.
3. **Investigation.** For a question about a trade-off, comparison or earlier result, request `guide:'index'` to list the `{id,title}` entries in `sections`. Choose one ID and use `guide:'section'` to retrieve that topic in `text`. A topic runs from its `##` heading to the next heading at the same level. Nested headings and links stay with the topic.

~~~js
const {execute} = require('./composer/operations.cjs')
const lookup = objects => execute('catalog', {model:'nocturne.room@1', objects})
const id = 'atlas-bookmark'
const item = lookup({id})
const recipe = lookup({id, guide:'recipe'})
if (recipe.assembly) console.log(recipe.assembly.module, recipe.assembly.settings)
// For supporting evidence, inspect the index before requesting a particular topic.
const index = lookup({id, guide:'index'})
if (index.available) {
  const section = index.sections[0].id
  const topic = lookup({id, guide:'section', section})
  if (topic.available) console.log(topic.title, topic.text, topic.url)
}
~~~

~~~powershell
'{"model":"nocturne.room@1","objects":{"id":"reading-lamp","guide":"recipe"}}' | node composer/cli.cjs catalog -
'{"model":"nocturne.room@1","objects":{"id":"meridian","guide":"index"}}' | node composer/cli.cjs catalog -
~~~

Every guide response keeps the requested `id` and gives the parent `study`, the requested `guide`, its `path` relative to `scenes` and its local file `url`. Resolve a relative image or reference from the Markdown with `new URL(relativeLink, topic.url)`. The lookup never follows links in Markdown. If the document is missing or still being prepared, `available:false` lets the caller continue with the item record. An unknown topic in a published index returns `UNKNOWN_ID` at `/objects/section`. Refresh the index after a study update.

Once the reviewed room is published, an available recipe also returns `assembly`. A component returns the same assembly as its parent. Use `module` for the Python builder and `settings` for the exact defaults used in that room. Its `path` is relative to `scenes` and `url` points to the local Python file. The globe can use `star_glass/examples/vitreous/study.py`, the lamp can use `reading_lamp/examples/fitting/study.py`, and the atlas uses `atlas/study.py` under `studies/`. Earlier revisions use the base `study.py` even if an example is present locally.

The recipe checks the selected file against `fileSHA256` after converting CRLF to LF, and verifies the recorded study and room manifests against `revisionSHA256` and `roomSourceSHA256`. Compare `roomGeometrySHA256` with the approved room geometry. A missing or mismatched entry file fails the recipe check. The query never executes Python. Original-only rooms, indexes and individual investigation sections omit `assembly`.

Only rows whose `study` is `star-glass`, `reading-lamp` or `atlas` support guide lookups. The command accepts no path or filename. There is no bulk archive request.

## Find the matching frame

When the independent review is complete, `catalog({model}).objects.revised` identifies the approved geometry, sources and number of parts. Querying an item by ID then returns `parts` for the original room and `revisedParts` for the revision. A printed plate can have an empty `revisedParts` array because it shares a surface with the page. In that case `sharedSurface.parts` names the page and `sharedSurface.note` explains the association. The two sets of Blender names can differ even on unchanged items.

The original preview and samples are always at the top level of `resolve`. A `revised` result, when present, gives the second image and its five readings at the same camera, hour and effective lamp state. The local link also keeps the authored switch setting and locks. Each half of `diff` carries its own result.

~~~js
const room = execute('resolve', {spec:lit})
const pair = [room.preview, room.revised?.preview]
const revisedLink = room.revised?.url
~~~

## Review with the methods library

The three study records include a `concepts` array of stable IDs and an ordered `methods` list of visual checks for this particular object. Pass the IDs to the [Concepts library](../../concepts/README.md#design-briefs-over-mcp) to see examples, interactions and guidance. The method lookup leaves the room and all locks unchanged.

~~~js
const atlas = execute('catalog', {model, objects:{id:'atlas'}})
const guidance = execute('catalog', {concepts:{ids:atlas.concepts}})
const checks = atlas.methods.map(m => [m.id, m.check])
const pairs = atlas.comparisons.map(p => [p.id, p.view, p.left.url, p.right.url, p.note])
~~~

The `comparisons` array contains pairs of fixed evidence images. The `mesh` pair isolates geometry and the `finish` pair isolates surface response. Each side’s `url` identifies a local image independent of the current Mood settings. An empty array indicates that no matched pairs have been registered for this study.

Open a pair’s `view` to see both images and the reason for comparing them. For the [lamp’s star band](index.html#item=reading-lamp&method=roughness) and the [numbered dial](index.html#item=star-glass&method=roughness), `roughness` holds the camera, shape and light fixed. Compare the [glaze over silver](index.html#item=star-glass&method=glaze) separately to see how the finish responds on a curved dial. The [sampling experiment](../edition/qa/SAMPLING.md) isolates the effect of tracing more rays.

When the reviewed room is published, the `macro` pair compares an earlier design with its revision at the same 18× framing, at 06:15 with the lamp off. Both images use 28 samples per pixel. Each side includes `samples`, `webpSHA256` and a `view` link into **Inspect detail**. The earlier design uses `earlier=1`. Several design choices changed together, so use the geometry and finish pairs to isolate a cause.

The [first inspection](proofs/early.json) remains available separately at 12 samples per pixel. Its files retain the `-early.webp` suffix. The historic CPU comparison uses `matched.json` and `-matched.webp` images and has no `device` field.

When the renderer records a device, the comparison uses `matched-device.json` and `-matched-device.webp` images. The `macro` pair exposes a single `device` object with `backend`, `name`, `helperSHA256` and `launcherSHA256`. All four fields must agree across the earlier render, the revised inspection and the room. A missing or different record in any one set invalidates the comparison. Switching render devices can change pixels even when the design stays the same.

`userVisual` stores an approximate, dated visual judgement. `reviewVisual` is the independent assessment of the candidate. A missing judgement is `null` on a study root. Both use a scale of ten. Neither is derived from the five levels of construction, and component rows do not inherit an assembly's rating.

## Reproduce a close inspection

When the reviewed collection is present, each primary object record includes `zoom`. Its four entries have factors 1, 2, 6 and 18. The two images at each step are the same build at 06:15 with the lamp off and at midnight with it on. This is a fixed pair for inspection. Use Mood for other lighting conditions or a lamp-only comparison at a specific hour.

~~~js
const atlas = execute('catalog', {model, objects:{id:'atlas'}})
const detail = atlas.zoom.find(view => view.factor === 18)
const corner = detail.images.find(image => image.frame === '0615-off')
console.log(detail.rect, detail.width, detail.height, detail.check)
console.log(corner.image, corner.webpSHA256, corner.url)
~~~

`rect` is the left, top, width and height in whole-room pixels from the top left. The nested native image dimensions are `width` and `height`. For a point in the full room, subtract the rectangle origin and multiply by the factor to find the point in the new view. Coordinates refer to pixel edges. `image` opens the file and `url` opens the corresponding viewer state. The WebP digest verifies the selected image. The catalog query does not move the camera or change a saved design.

At 2× and closer, `scale.mmPerPixel` and `scale.widthMm` give the local pitch and image span at the depth of `scale.surface`. The point in `scale.point` is in the full room. The reference spans a plane parallel to the camera. It estimates the size of a mark in the image. A curved or sloping surface can be longer than its projection.

Use [the placement API](../../library/AGENTS-API.md#reusable-scene-placement) for a separate, fitted Station panel or cuff. Those designs and placements keep their own cameras and locks.
