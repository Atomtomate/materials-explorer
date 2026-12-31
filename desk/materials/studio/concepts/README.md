# Concepts library

[Browse by need](index.html) · [Light in matter](transport/index.html) · [People and animals](figures/index.html) · [Explorer studies](index.html#collection=studies) · [Worked examples](../../../../examples/constellate/index.html)

Start with a change you can describe. If a handle looks like it is floating, search for [floating](index.html#q=floating), compare the hanging and lifted grip, then follow **Lift the drawer pull** to see how its shadow moves. If the problem is a bright streak, follow **Specular reflection** from the cabinet example. Both routes use the same records.

Each entry has a primary group, a plain-language need, an explanation, a direction for a design brief, a visual check and related techniques. The related links can cross groups. The divider compares two views. The buttons below it show either view in full. Copying a prompt only copies text.

## Search by describing the problem

Try a sentence in the search box and press Enter. Under **Suggested techniques**, each result names the clues that led to it. When a matching study is available, the viewer shows its comparison alongside the advice.

| What you notice | What to check |
| --- | --- |
| [The handle leaves no shadow on the wood.](index.html#q=The+handle+leaves+no+shadow+on+the+wood.) | Lift the pull. Follow its shadow across the grain and check where the two feet meet the drawer. |
| [The book looks like a solid block.](index.html#q=The+book+looks+like+a+solid+block.) | Trace a lifted page to the point where it touches the sheet below. |
| [Glare hides the stars behind the glass.](index.html#q=Glare+hides+the+stars+behind+the+glass.) | Compare the reflected light with the visibility of the stars. |
| [The lamp is switched on but the paper stays dark.](index.html#q=The+lamp+is+switched+on+but+the+paper+stays+dark.) | Switch the lamp at a fixed hour and compare the light reaching the paper. |
| [The lamp’s blue star band looks flat.](index.html#q=The+lamp%E2%80%99s+blue+star+band+looks+flat.) | Compare the window reflection on the brass with the ripples in the enamel beside the stars. |
| [The globe’s numbered scale looks flat and artificial.](index.html#q=The+globe%E2%80%99s+numbered+scale+looks+flat+and+artificial.) | Watch the two bright lines above 40 as roughness increases. Check whether the blue field still looks flat. |

[Ask about both finishes together](index.html#q=The+lamp%E2%80%99s+blue+star+band+and+the+globe%E2%80%99s+numbered+scale+both+look+like+flat+textures). Both study links appear. Select **PBR materials** for the lamp or **Roughness** for the globe to change the comparison. Each pair keeps the shape, camera and light fixed. Shorter descriptions such as “flat blue star band” and “the scale on the globe looks artificial” work too.

Wording matters. “The pull casts no shadow” describes a missing effect. “Leave out the shadows” excludes the effect. For a precise lookup, search for the technique by name.

## Find a construction by material

Start with [paper](index.html#q=paper), [leather](index.html#q=leather) or [attachments](index.html#q=attachments). Each search opens an example and a practical check. Try a symptom to narrow the comparison.

| Search | Useful evidence |
| --- | --- |
| [Overlapping paper sheets](index.html#q=overlapping+paper+sheets) | Settle the lower sheets before raising a tip. The unprinted pair shows why lifting every edge left dark slots. |
| [Backlit paper](index.html#q=backlit+paper) or [torn paper fibres](index.html#q=torn+paper+fibres) | Test transmission at fixed geometry. Inspect the longest strands against the shadow below the cut. |
| [Leather grain looks like scales](index.html#q=Leather+grain+looks+like+scales) | Separate pore detail from larger creases. Compare the same curved return with two finishes. |
| [Leather attached to a panel](index.html#q=leather+attached+to+a+panel) | Follow the skin around the support and under the edge. A continuous highlight can hide a folded face. For rigid hardware compare the [drawer pull](index.html#q=The+handle+casts+no+shadow.). |
| [Enamel over engraved silver](index.html#q=enamel+over+engraved+silver) or [cobalt glass over machined silver](index.html#q=cobalt+glass+over+machined+silver) | Compare a coating with separate enamel. Look for silver glints beneath the reflection below 40. The sliding rule also changes finish. |
| [Tint on a glass surface](index.html#q=tint+on+a+glass+surface) or [blue glass on the star band](index.html#q=blue+glass+on+the+star+band) | Move the tint into the glass. Check that the reflected window stays pale as the edge turns navy. |

An agent can send `{"concepts":{"task":"How do I attach leather to a panel?"}}` or `{"concepts":{"q":"paper"}}` to `catalog`. Read each returned `checks` entry for the direction, inspection and local comparison images. When it includes `evidence`, pass **that value** as the next `catalog` input. This retrieves just the relevant experiment, including rejected trials. The initial request needs no study name or ID. [Illustrated progress](../scenes/studies/atlas/progress.html) shows those decisions together.

## Light in matter

On an optical detail query, follow `research.field` to the principal application in the [Tide Gate](../scenes/tide_gate/index.html). The `research.fieldStudies` array lists each relevant case with its ID, link, short title and observation to check. A meniscus in a gauge may lead to refraction and bulk absorption. Both records also link to [the working fluids](../scenes/tide_gate/index.html#study=fluids). Compare a [sunlit shelf](../scenes/tide_gate/index.html#detail=shallows) before treating a bright ripple as a change in water colour. A copy without the field reader omits these optional links.

[Fourteen optical studies](transport/index.html#view=table) have a controlled pair, a measurement, sources, limitations and a proposed experiment. Open a concept, drag the divider and follow its study link for the full images. The [bench notes](transport/README.md) give the sample counts, units and reproduction commands. [Open experiments](transport/index.html#view=next) separates untested ideas from observations. The [Tide Gate ledger](../scenes/tide_gate/LEDGER.md) tracks which questions have also been tried together in a harbour.

| Visible problem | Separate these effects |
| --- | --- |
| [A gap closes between two distant markers](index.html#concept=airlight) | [Direct loss](transport/index.html#study=extinction), [light added along the path](transport/index.html#study=airlight) and [scattering direction](transport/index.html#study=phase) |
| [Sparks in a shaft of daylight](index.html#concept=dust) | [Resolvable flecks](transport/index.html#study=dust), [condensed droplets](transport/index.html#study=condensation) and [cloud self-shadow](transport/index.html#study=clouds) |
| [The edge of thick glass looks dark](index.html#concept=absorption) | [Bulk tint](transport/index.html#study=absorption), [angle and index](transport/index.html#study=transmission), [rough interfaces](transport/index.html#study=frost) and [a long water path](transport/index.html#study=water) |
| [A glowing bead seems painted on](index.html#concept=emission) | [Received light](transport/index.html#study=emission), [bloom](transport/index.html#study=bloom), [prompt response](transport/index.html#study=fluorescence) and [persistence](transport/index.html#study=afterglow) |

## People and animals

[Seven comparisons](figures/index.html) show how to choose a ready-made person or animal and finish it in Blender. The [guide](figures/README.md) starts with the size of the figure in the picture, then gives the tool, its licence, the settings and what was tried. Agents can follow the [step-by-step guide](figures/AGENT-GUIDE.md). The people are stand-ins and are not realistic.

| Visible problem | Start here |
| --- | --- |
| [A character looks computer made](index.html#concept=base) | [Choose the base by its worst close view](figures/index.html#base) |
| [The scene needs a believable person](index.html#concept=figure) | [Pick the body by distance](figures/index.html#figure) |
| [Skin shows through a skirt or sleeve](index.html#concept=garment) | [Check clothes in the final pose](figures/index.html#garment) |
| [Hair looks like a solid cap](index.html#concept=hair) | [Turn a hair mesh into strands](figures/index.html#hair) |
| [The eyes look dead](index.html#concept=gaze) | [Give the eye a wet surface](figures/index.html#gaze) |
| [An animal looks like a toy](index.html#concept=animal) | [Start from a finished animal](figures/index.html#animal), then [add its coat](figures/index.html#fur) |

## What the comparisons show

For a complete object, start with [Building by object type](../scenes/studies/README.md). It connects each design check to a recipe for a book, optical instrument or lamp. Each recipe leads to the trials that informed it, including earlier results that still looked artificial.

For detail that disappears in the full scene, use [Camera angle](index.html#concept=camera) together with the surface technique. In the [observatory](../scenes/edition/REALISM.md), the same scale, lamp and cut page edges can be checked at successively smaller fields of view. Look for changes to the outline, the fit of parts and the surface response in that order. Then return to the whole room to judge the result at its intended size.

**Studies** link to an existing example, control or source study. A map pair compares channels on the same patch. A change of environment can change several light settings together. The caption identifies what to inspect. [Ambient occlusion](index.html#concept=occlusion) pairs an illustration with a counterexample from the material catalog.

**Illustrations** are matched 2D drawings of a visual effect. They do not add fields to saved designs or implement new renderer features. For instance, the screen-space reflection illustration shows a reflection disappearing as the source leaves the frame.

The two sequences preserve the order and terms in the creators’ public Instagram captions. The directions and comparisons here are original to this library.

- [Snow rally · 12 terms](index.html#collection=rally) follows [@holcdenis](https://www.instagram.com/reel/DhbFapateJF/).
- [Jet flight · 11 terms](index.html#collection=jet) follows [@twentyai.xyz](https://www.instagram.com/reel/DhZoMfENj_c/).

Both sequences lead to [particle simulation](index.html#concept=particles). Volumetric light and god rays stay separate so you can ask for diffuse mist or distinct shafts. The library works offline. Only the links to the original reels require internet access.

## Design briefs over MCP

The local `nocturne` server introduces the library in its instructions and in the descriptions of `catalog`, `new` and `patch`. A connected model can start with the user’s visual problem, even when the user has never named a technique. The client decides which instructions to share and the model chooses when to call the tool. Where a client needs a standing instruction, use this one.

> For visual design and critique, call `catalog` with `concepts.task` before selecting settings. Pick only the techniques that help the brief, preserve constraints and check the result at its intended size.

From the repository root, run `pnpm run setup` on a fresh checkout. Run `node desk/materials/studio/composer/examples/mcp-config.cjs` to print a local stdio client entry. Add the entry to a client that supports MCP or reconnect an existing `nocturne` server. The generator leaves settings alone. Concept queries are read-only and work offline without a renderer or a second model.

### A worked request

Suppose the designer says “The wrist gauge looks like shiny plastic, and glare makes it hard to read at 48 px.” A model can pass this argument to `catalog`.

~~~json
{"concepts":{"task":"The wrist gauge looks like shiny plastic, and glare makes it hard to read at 48 px.","host":"cuff"}}
~~~

The shortlist covers visual hierarchy, surface roughness, PBR materials and specular reflection. Start at the intended size, check the material, move the highlight off the reading, then soften it as needed. If the metal is already approved, refine the selection.

~~~json
{"concepts":{"ids":["hierarchy","specular","roughness"],"host":"cuff"}}
~~~

Read `items` for the matches and visual checks, `sequence` and `brief` for the suggested order of work and `together` for interactions and alternatives. `related` leads to other techniques, sometimes in another group. Use `{"concepts":{"id":"roughness"}}` to inspect one technique. Its `apply` and `verify` fields travel between subjects. The `prompt` and `check` fields belong to the specific example. Paths to the viewer, studies, comparisons and worked examples are relative to `desk/materials/studio`.

### Discovery options

Use `concepts` alone at the top level of `catalog`. These requests also work with the [CLI, Node and local HTTP API](../composer/AGENT-API.md). For example, from the repository root in PowerShell, run the following command.

~~~powershell
'{"concepts":{"task":"Ground a floating pull and soften the cast shadows.","host":"cabinet-editor"}}' |
  node desk/materials/studio/composer/cli.cjs catalog -
~~~

| Inside `concepts` | What the model receives |
| --- | --- |
| `{}` | Index with eight needs, collection names, concept IDs and resource URIs |
| `{"collection":"transport"}` | All light-in-matter studies in bench order |
| `{"collection":"figures"}` | People and animals, in the order of the study page |
| `{"id":"dust"}` | One comparison, the research brief, observations, limits, next test and references in `research` |
| `{"group":"surface","collection":"rally"}` | Browse one need within a collection, in source order |
| `{"q":"gauge.roughness"}` | The same search as the viewer, including suggestions for descriptions |
| `{"task":"Show steam without losing a small reading"}` | Up to four relevant techniques, reasons, a combined direction and checks |
| `{"id":"particles"}` | Full entry with both source credits, related IDs, examples and comparison metadata |
| `{"ids":["volume","rays"]}` | Exactly the requested techniques in the supplied order, with advice for using them together |

Pick one of `q`, `task`, `id` and `ids`. Apply `group`, `collection` or `limit` when browsing, searching or matching a task. On a search, `count` includes all matches before limiting. On a combination it counts the selected items.

The viewer and `q` try a word search first, except for explicit exclusions and material studies with more relevant evidence than incidental mentions in captions. If there are no word matches, the shared [matcher](matcher.js) ranks up to four suggestions. These results have `suggested: true` and each item lists its `matched` cues. Use `task` to go straight to ranking and get a combined plan. Either route can return `checks` with a study link, an observation to make and the IDs of the relevant returned methods. Each `href` starts from `desk/materials/studio`.

For the finish and material trials above, each matching check also includes a `comparison` object with `id`, `subject`, `labels` and `images`. The two image paths are relative to Studio and follow the label order. Describe the lamp’s blue star band or the globe’s scale as flat for the roughness test. Specify the layers for the silver or glass tint comparisons.

The matcher uses English cues and common exclusions. Check the shortlist against the brief and use exact IDs when needed. If the cues miss, browse by need. An unmatched task returns no plan.

Optionally supply `host` for defaults (`cabinet-editor`, `cuff`, `control`, `cabinet` or `station`) or `spec` for a complete saved design. For a placement, pass its embedded `design` as `spec`. Inspect `design.controls` for effective values, sources, locks and the locked children a shared field `protects`.

Each `testWith` lists candidate controls to inspect with `describe`. It excludes locked fields and shared settings with protected dependents. `guidanceOnly` marks an idea with no available control. When all relevant controls are protected, the combined brief gives a visual check and leaves their settings alone. A study link or illustration alone says nothing about editability. Use `patch` and `diff` separately when edits are appropriate.

Resource-aware clients can read `materials://concepts/index` or `materials://concepts/roughness` and the other listed entries as JSON. Tool-only clients can retrieve the same records with `catalog`. Reduced portable copies omit `concepts` from `catalog` when the library is absent.

### Inspect the visual result

Follow the MCP resource link returned with `concepts.id` or read `comparison.uri` on the detail record to fetch a single labelled A/B image. For example, `materials://concepts/roughness/comparison` returns [the polished and matte gauge](previews/roughness.webp) as a WebP. In each image, the first label is on top and the second is below. `comparisonKind` distinguishes images from existing studies (`assets`) and explanatory drawings (`illustration`). The [sun shafts example](previews/rays.webp) is a drawing.

The comparison resource template is `materials://concepts/{id}/comparison`. It accepts published concept IDs only. Browsing and matching return text, so the model can decide which comparisons to inspect.

## Reuse and extend

[The shared index](library.js) runs from disk as a classic browser script and exports the same records for Node. From the repository root, an agent can look up an effect or list an ordered collection.

~~~sh
node -e "const lib = require('./desk/materials/studio/concepts/library.js'); console.log(lib.find('floating'))"
node -e "const lib = require('./desk/materials/studio/concepts/library.js'); console.log(lib.find('', 'jet').map(c => c.title))"
~~~

Use `byId.get(id)` for a concept and `examplesFor(id)` for its gallery links. A study URL is relative to this directory. The prompt describes a visual direction. Check the editor’s supported controls and locks before applying settings.

1. Add a stable ID to `concepts` and choose one primary group. Include a short need, plain-language `cues`, reusable `apply` and `verify` guidance, an example prompt and check, and related IDs. Place it in the working order in [plan.cjs](plan.cjs) and document any specific interactions. Only map real editor controls in [agent.cjs](agent.cjs).
2. Connect the ID to relevant gallery rows in `examples` or provide a `study` link. Add caption terms under `sources` only when verified.
3. Define both views in [comparisons.js](comparisons.js). Look up baked previews by their authored changes. For an illustration, add the visual variation in [illustrations.js](illustrations.js).
4. When a comparison, title or drawing changes, run `node desk/materials/studio/composer/bake-concepts.cjs` from the repository root. This uses the offline browser to rebuild the small images and their [manifest](previews/manifest.json). Reading an image through MCP needs neither a browser nor a renderer.
5. Add [discovery cases](../composer/qa/discovery.json) for the problem, another way to describe it and a counterexample. Use `want` and `avoid` for the required and unwanted methods. For a known study, set `object` and `first` to check the study and leading method in the live viewer. Run `node --test desk/materials/studio/composer/qa/discovery.test.cjs` from the repository root to check both query paths.
6. From the repository root run `pnpm test`, `node desk/materials/studio/composer/qa/concepts.cjs` and `pnpm run check`. The browser check exercises the same descriptions, follows study links and visits each concept from disk at desktop and phone widths.

For a fresh quality check, ask a second person to describe the problem without seeing the cue list. Record the first result before changing any matching rules. Once a phrase has informed a change, keep it as a regression case. Passing that case measures whether the fix still works.
