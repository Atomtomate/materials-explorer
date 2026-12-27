# Fitted scene placements

Place [Station 3A](../index.html?place=station) on the oak bench or the platform railing. Place the [wrist cuff](../index.html?place=cuff) on the oak bench. Each saved `nocturne.placement@1` document contains the original instrument in `design`, including its camera, locks, material choices and seed. The surrounding scene has its own support, transform, camera and light.

| Design | Supported placements | Scene cameras | Scene lights |
| --- | --- | --- | --- |
| Station 3A | `bench`, `rail` | `front`, `raised` | `design`, `parlour`, `platform` |
| Wrist cuff | `bench` | `high`, `low` | `left`, `right` |

The first entry in each column is the default. The bench allows horizontal travel from −8 to +8 mm in 1 mm steps. The railing has fixed brackets at the centre. Both assemblies keep their physical scale. The cuff turns −90° about X and sits 6 mm below the origin to rest all four strap ends on the wood.

## Save and replay

From `desk/materials/studio`, the [same JavaScript](engine.js) runs in Node or as `window.NocturnePlacement` after the instrument and Station scripts. The following example changes only the panel's support. It keeps the original daylight on the platform.

~~~js
const P = require('./library/placement/engine.js')
const panel = P.example('station')
const options = P.list(panel)
const onOak = P.create(panel)
const onRail = P.patch(onOak, {support:'rail'})
const saved = JSON.stringify(onRail, null, 2)
const reopened = P.parse(saved)
const view = P.resolve(reopened)
const editor = P.link(reopened)
~~~

`P.list()` returns all three supported combinations. `P.list(design)` filters them to compatible supports, cameras, lights and offset bounds. `P.example('cuff')` and `P.example('station')` return the two saved study designs. Any validated cuff or Station design can replace the example.

Use `P.patch(record, {camera:'low', lateralMm:3, 'gauge.reading':47})` on a cuff to change the scene and a design field in one operation. The original design engine checks locks, including inherited locks. An invalid edit rejects the whole operation and leaves the input unchanged. To move a displaced panel to the fixed brackets, supply `{support:'rail', lateralMm:0}` together.

## What the record means

- `P.validate(record)` and `P.canonical(record)` return the same canonical object. The stored offset is `transform.translationMm[0]`. The other coordinates, rotation and scale are checked against the selected support. `P.schema` describes the JSON structure. Canonicalization also checks the nested assembly graph and its derived bindings.
- `P.resolve(record)` includes the validated `spec`, resolved `assembly`, support, transform, offset, scene camera and `cameraPlan`. Station's `lightingValues` use the original design light and air settings or a complete named preset. The cuff's `lightingPlan` uses one of two calibrated key positions. Changing the scene lighting preserves the original light settings in `design`.
- `P.link(record)` returns a link relative to [the instrument editor directory](../index.html). `P.fromHash(location.hash)` restores it. `P.parse(text)` also detects duplicate JSON keys. Rejections carry `error.issue.code`, `path`, `message` and optional `allowed`.
- `P.preview(record)` returns an image path relative to [the bundled output folder](../../../../../output/nocturne/) only when the effective render inputs match an archived frame. A return value of `null` means a fresh render is needed. The available frames come from the [Station study](../../../../../output/nocturne/scene-trial/index.html) and [cuff study](../../../../../output/nocturne/bench-study/index.html).

[Agent interface](../AGENTS-API.md) · [Placement tests](../qa/placement.test.cjs) · [Original trial procedures](../trial/README.md)
