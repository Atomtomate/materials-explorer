# Signal panel commands

[Open the station](../index.html?host=station) · [Shared agent commands](../AGENTS-API.md) · [Station schema](schema.json) · [Lamp controls](catalog.json)

Use `nocturne.station@1` for the panel with a reusable gauge and signal lamp. Choose this model on creation and discovery. Existing designs identify their own model. The same 17 commands work through Node, the CLI, MCP and the Studio loopback endpoint. Without an explicit model, creation still opens the original cabinet.

## Start with a saved panel

Use Node.js 22 or newer from `desk/materials/studio`. The [amber panel](examples/station.json) starts at 65% with the signal at 75%. The [ruby signal](examples/ruby.json) has a locked nickel housing and ruby lens. The [green signal](examples/green.json) locks its copper gauge override and the lamp power.

In Windows PowerShell 5.1, the first line keeps Unicode labels intact on both sides of the pipe.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
'{"model":"nocturne.station@1"}' | node composer/cli.cjs describe -
'{"model":"nocturne.station@1","component":"lamp"}' | node composer/cli.cjs describe -
node composer/cli.cjs resolve library/station/examples/ruby.json
'{"scene.view":"lamp","lamp.power":0.4}' |
  node composer/cli.cjs patch library/station/examples/ruby.json - |
  node composer/cli.cjs link -
```

The last command prints an editor link for a close-up with the same nickel housing and ruby lens at 40% power. All four views are orthographic. `full` frames both instruments, `gauge` centers the dial, `movement` follows its wheels and `lamp` centers the optic. Changing the view preserves both assemblies and all local settings.

## Trace a shared finish and protect a local override

All edits return new documents. The saved `values` object contains explicit inputs. A local `null` inherits the shared setting. `resolve` reports effective values and their sources. The three instances carry typed material bindings and their own explicit overrides.

```js
const assert = require('node:assert/strict')
const {execute} = require('./composer/operations.cjs')
const model = 'nocturne.station@1'
const initial = execute('new', {model})
const edit = (spec, changes) => execute('patch', {spec, changes})
const metals = spec => {
  const [panel, gauge, lamp] = spec.instances
  return [panel.bindings.hardware.id, gauge.bindings.housing.id, lamp.bindings.lampHousing.id]
}

const copper = edit(initial, {'materials.alloy':'copper'})
assert.deepEqual(metals(copper), ['copper','copper','copper'])

const ruby = execute('recipe', {spec:copper, id:'ruby'})
const protectedLamp = execute('lock', {
  spec:ruby, locks:['lamp.alloy','lamp.lens','lamp.power']
})
const next = edit(protectedLamp, {'materials.alloy':'brass','scene.view':'lamp'})
assert.deepEqual(metals(next), ['brass','brass','nickel'])
assert.equal(next.instances[2].bindings.lampLens.id, 'ruby')
assert.equal(next.values['lamp.power'], 0.9)
assert.deepEqual(next.instances[2], protectedLamp.instances[2])

const inherited = execute('lock', {spec:initial, locks:['lamp.alloy']})
assert.throws(() => edit(inherited, {'materials.alloy':'nickel','gauge.reading':15}),
  error => error.issue.code === 'LOCKED' && error.issue.path === '/values/lamp.alloy')
assert.equal(inherited.values['gauge.reading'], 65)
console.log(execute('diff', {a:protectedLamp, b:next}).effective)
```

`lock` replaces the full list of locks. Direct writes to a lock fail even when the value is unchanged. An edit that changes a locked inherited value also fails atomically. The `lamp-shared` recipe writes `null` to `lamp.alloy`, `lamp.roughness` and `lamp.wear`. A lock on any one of the three rejects the entire recipe with `LOCKED`, even if that field already inherits. The `lamp-off` recipe changes only power, so the lens colour survives.

## Compare, move and replay

```powershell
'{"lamp.lens":["amber","ruby","green"],"lamp.power":[0,0.75,1]}' |
  node composer/cli.cjs sweep library/station/examples/station.json -
'{"width":900,"views":["full","gauge","movement","lamp"]}' |
  node composer/cli.cjs export library/station/examples/station.json - --out panel.zip
node composer/verify.cjs panel.zip
```

The sweep returns nine designs in catalog order. The ZIP contains the complete design including power, lens and locks. Its finish recipe carries the lens and surface overrides. Power belongs to the design’s response controls. Choose an unused filename for each export. For a new render, see [renderer setup](../../composer/RENDERER.md). The editor’s live preview approximates the lighting.

The [station engine](engine.js) also provides three explicit model conversions.

```js
const Station = require('./library/station/engine.js')
const instrument = require('./library/scenes/examples/cuff.json')
const panel = Station.fromInstrument(instrument)
const cabinet = Station.toInstrument(panel, 'cabinet')
const gaugeOnly = Station.projectGauge(panel)
```

`fromInstrument` retains common controls, view, angles and locks and supplies initial lamp values. `toInstrument` accepts `cuff`, `control` or `cabinet`. It drops lamp fields and their locks, converting a lamp close-up to a full view. Both operations honor the host lock. A locked lamp view prevents conversion to a host without that view. Keep the station design to recover its signal later.

`projectGauge` creates a separate `nocturne.scene@1` cuff for the inspector. It maps `lamp` to `full` and preserves other views. Even when `scene.host` or `scene.view` is locked, the projection succeeds and retains those locks on the projected values. The source panel stays unchanged.

For offline browser use, load `../scenes/data.js`, `../scenes/engine.js`, `data.js` and `engine.js` in that order. The global is `Station`. Run `node library/station/compile.js --check` and `node --test library/station/engine.test.cjs` to verify the local definitions. The structural schema enumerates exact fractional stops. Apply `validate` or `Station.canonical` as well to check the relationships between controls, cameras, material references and sockets.
