# The Tide Gate

An outdoor study for Constellate’s Materials Explorer, begun 28 December 2026. **Keep the futuristic steampunk world.** [The first painting](art/first-light.png) sets the form and palette. [The revised painting](art/water-and-glass.png) adds sea mist, oil, filter glass, a freshwater spillway and submerged steps. The compartment sizes and sight lines below govern the 3D assembly. The paintings set an art direction only. Use original geometry, light and materials for all experimental images.

## Scene

A tiny hydrofoil crosses an inlet on its way to the opening in a giant celestial gate. A brass signal in the foreground echoes the two open arcs at sea. Its jewel hangs over a crescent of ivory. A deep blue pressure pedestal, hydraulic levels, an opal pilot, splash droplets, braided lines and warm steam belong to a working instrument. A spring spills out of the aqueduct on the left. Beyond the near shoal a dark channel carries a line of lantern buoys into a low mist bank. A ringed planet hangs over observatory domes in the blue. Read the clouds by their shadow on the water. Read the depth by the disappearance of the submerged steps.

**Latest user direction** — strength and character in the glass and materials matter, with multiple fluids and sources of water, a conspicuous mist bank, visible shifts of depth and distinct light sources. Apply artificial lighting at dawn and night only. Daylight leaves all local emitters off. Two distant light towers beyond the gate extend the mist sightline. The whole-scene session adds their optics and air behind Y = 104 m. This is a design study. No backend work.

## Common coordinates

Use Blender 5.2, metres. Positive X points towards screen right, Y out to sea, Z up. Camera at (0, −3.4, 1.64) looks at (0, 15, 1.8608). Perspective 32 mm, horizontal sensor 36 mm, horizontal fit, zero shift. Gate 16∶9. Waterline Z = 0. Three buoys at (7.4, 12.4), (14.5, 32.4), (22.3, 56.6) with striped bodies through Z = 0.84 and lamps centred around Z = 1.18. Boat near (1.8, 14.5, 0), gate centre (21.5, 65, 7.4). The spring strikes at (−1.17, 19, 0), and a sideways current carries the aerated plume to (−3.9, 19, 0). The initial impact was moved right to clear the foreground signal. Keep the existing water and mist plume anchor. Distant light tower pupils sit at (34.5, 123, 10.5) and (68.4, 194, 11.5). The camera can see the shallow bottom on the lower right.

The shared signal centre C is (−0.98, −0.25, 2.025). The local horizontal axes are U = (cos φ, sin φ, 0), V = (−sin φ, cos φ, 0), φ = atan2(0.98, 3.15). Positive U is to the right, negative V is towards the viewer. For local (u, v) and an absolute height h use C + uU + vV + (0, 0, h − 2.025). This prevents the oil gauge, gemstone, scale, glass and outer brasswork from occupying the same space.

I supply the camera, world, remote illumination and the scene. The key points towards the sun in the direction (sin a cos e, cos a cos e, sin e). For a standalone comparison at dawn use azimuth a = 25°, elevation e = 8.2°, SUN energy 4.8, angle 0.65°, RGB (1, .68, .385). Start with sky fill in linear RGB (.17, .30, .56), AgX Medium High Contrast and zero exposure. Match within a comparison. The night has cool moonlight. Do not change global lights, exposure, the camera, world or renderer from the drop-in module.

The shared full model uses a 22.5° dawn bearing after a [sightline check](LEDGER.md) revealed the original ray passed directly through the right-hand gate pier. The standalone 25° controls remain valid at their original bearing. The pilot also supplies a separate caged reading lamp and the observatory watch controls selected windows. The clock face and telescope remain passive.

## Ownership

### T1 · Marine haze and sea smoke · `air/`

Hold the three striped marker lanterns at different distances. Can changing the angle and height distribution of scattering recover the ferry silhouette while retaining a bright sea-smoke ribbon? Compare equal direct optical depth across at least two distributions, quantify contrast and document the direction convention. Distinguish the volume from the local valve plume.

Build only sea mist, low sea smoke and optional thin haze within −66 ≤ X ≤ 66, 3.5 ≤ Y ≤ 104, 0.13 ≤ Z ≤ 12. Feather edges, leave the foreground dry, clear sight through the gate and a break over the first marker. Own no sky, water surface, prop or deck steam. Put visible layered sea smoke in front of the remote markers, with a blue-white bank catching light where the freshwater plume travels past (−3.9,19,0). Keep the ferry legible. Include a bounded patch that can catch the gate beam at dawn/night. I supply the actual lights and the short spray at impact.

### T2 · Broken cloud and planetary light · `sky/`

Sculpt a sunlit broken cloud bank under the rings of a huge planet. Examine self-shadow, multiple scattering and the effect of one gap on the backlight. Provide a clear rendering-cost check and a held-density bounce or phase study. Find at least one visual breakdown with a credible technique. Preserve blue gaps and the low buff edge of a crisp dawn.

Own the broken cloud bank only. Keep the main bank around 320 ≤ Y ≤ 520, −285 ≤ X ≤ 285, 10 ≤ Z ≤ 104 m. Keep a direct opening toward the sun around X/Y = 0.47, Z/Y ≈ 0.158. Let the planet read at upper left. I provide world, planet, visible sun and single directional light. No duplicate background dome, sun disk or helper lights. A bounded surface/volume hybrid is fine if identified. Keep the sky clear of additional emitters, especially at night. Retain the cloud geometry across moods.

### T3 · Water paths and the tidal shelf · `water/`

Build the teal tidal inlet with a shallow, legible patch of bottom in the near right corner and fine rippled reflections in the distance. Separate path loss, scattering and a moving boundary. Compare a true clear control, pure water and at least one visibly different water type or well-founded approximation at the same path. Investigate caustic light only if supported. Keep measured coefficients, units and any art direction distinct.

Own the sea surface, contained medium, submerged bed, submerged stair and receiving freshwater plume. View out to Y = 280 m, X ±220 m, inland start Y = −4 m. Mean water Z = 0, modest ripples within ±0.06 m. Foreground X = 0.9 to 5 m, Y = 2.45 to 7.5 m. Here pale broad limestone steps with blue mosaic edges under clear mint water descend diagonally, each less distinct, into a much deeper indigo channel, all one continuous body. Add a few stones or weed if useful. Provide design evidence for changing depth, water type and a freshwater plume passing through (−3.9,19,0). I own the actual cascade and spray, a depth rod at (2.12,3.98,0), the wake, buoys and hull. Keep the shoreline on my side. Ensure the water works with objects penetrating it. Avoid a camera overlay or emissive foam.

### T4 · Star glass, coatings and droplets · `glass/`

Build the signal’s thin hollow protective glass shell. First preserve a readable star through it, then investigate at least two distinct levers such as bulk tint vs incidence, coating vs reflection, or dew beads vs a rough boundary. Show stationary controls, an oblique probe and an angle or depth check. Keep dew sparse at the lower edge. The user values faceted star glass with character. Avoid frosting the entire face.

Own the protective shell and any droplets only, centred on the signal. Outer radius 0.398 m, inner radius 0.382 m. Keep all dry shell geometry between radii 0.378 and 0.402. Droplets may reach 0.409. Preserve a clear central view. The signal session owns the interior. I own the outside frame, hoops, pedestal and clamps. Do not copy its gem into the integrated module. Use a removable simple test pattern separately. The separate fluids session owns the other glass types on the lower pedestal. Make droplets visible against dawn mist.

### T5 · The star and its stored light · `signal/`

Build the actual signal inside the glass. A carved translucent or opaline ice-blue eight-point compass star hangs from slim gilt wires in front of a partial ivory tide scale. Investigate visible light on the scale, the difference between response to excitation and persistent afterglow, and a way to tune the halo without faking illumination. Give the tiny instrument character and keep the open glass largely transparent. A measured spectral or time-domain extension is welcome. Identify what is illustrative.

Own the jewellery, interior support and scale within radius 0.36 m of the signal centre. Jewel outer radius roughly 0.135 m. Place the pale witness scale as a crescent on the left and behind, leaving plenty of negative space. Two hairline poles may extend exactly to local (0,0,±0.373) m. I fit outer collars, the glass session owns the shell. No postprocessing in the drop-in module. A close-up bloom experiment is separate. Use the blue-luminous state for field. The active source is controlled by scene['tideStar']. The daytime control must preserve the physical gem while disabling artificial light.

### T6 · Sight glasses and working fluids · `fluids/`

Create a miniature working pressure instrument with genuine liquid boundaries. A capillary sight glass of amber hydraulic oil with a meniscus and a few discrete trapped bubbles, an adjoining clear aqua column at another level, a tiny ribbed ruby filter or warning jewel, and a frosted opal pilot that backlights the levels at dawn and night only. Make the differences legible at the original camera and in close views. Compare equal paths of two liquids and clear vs transmitting frosted or colour-filter glass. Record which properties are measured and which are proxies. Explore curved interfaces and an angled independent control.

Own the sight assembly attached to the front-right of the cobalt base. In the signal tangent coordinates in the brief, u = 0.053…0.302, v = −0.331…−0.216, world Z = 1.220…1.551 m. Tubes run vertically, with one dominant diameter around 0.064 m. Site twin capped tubes on a brass backplate with a working pilot and tiny ruby jewel. I reserve a flat mount with face v = −0.216, and fit the pipe from your left edge at u=.053, v=−.26, world Z=1.264 m. Pilot group follows scene["tidePilot"]. Zero artificial light at day. The crystal sphere above and the seawater belong to other sessions.

### T7 · Dry motes in the signal locker · `dust/`

The user notes there is little visually convincing room for dust on a wet landing. Give dust one dry, sheltered home inside the signal’s supporting wooden drum. Make a purposeful small craftsman’s mechanism with worn cotton line or a felt brake pad, dark backing and a narrow louvred opening admitting daylight at a grazing angle. The main shot stays uncluttered. In close view demonstrate a genuine shaft with a faint background medium and separately resolved airborne flecks. Compare the same motes with a shutter open and closed, with and without the motes, and ideally a second sampling seed. Diagnose flicker and scale. Explicitly distinguish unresolved dust from motes, condensation and spray. Use modestly sized renders with real lighting. This is a new piece of the painting developed by the user after the original.

Own the short oak support drum under the pedestal, including its body, an inset service opening, louvre, dry volume and motes. Signal coordinates U,V per BRIEF.md. Drum centred at (u=0,v=0). Radius .46 m, base at world Z=.805 touching the deck, top 1.197 touching the pedestal. Use a roughly round or faceted wood form, brass banding, dark wood, high calibre craft. Make a visible small opening facing camera/−V with the optics inside the base and the sun slot clear to the right. Dawn key direction azimuth +25°, elevation +8.2°. Day key +38° at elevation +37°. Night has only cool moonlight locally. Actual sun, no hidden light. You can have a separate close view to see dust properly. Anything you add must fit within radius .48 and those heights. Keep the centre-front roll between u=−.28 and .28 clear of external obstacles. I own the solid blue and brass parts above 1.197 m and will keep rope, flowers and pipes away from the aperture. No scene changes outside this component. Place the drop-in module, report and test inside dust/. The control for integration should leave your geometry unchanged and toggle the dust. No need to render the full scene. Save a close camera recipe as data as well as comparison images.

### T0 · Whole view

The coordinating session owns this folder’s top level, whole-scene runner, gate, hydrofoil, steam valve, waterfall, glass buoy lanterns, wake, lighthouse beam, jetty, wood outside the service drum, ropes, star frame, dome city, sky, planet, review reader and shared ledger. It also owns the introductory studies in `../../concepts/transport`. Other sessions own only their named subfolders. Star Glass interior work remains parked.

## Hand back one component

Each topic gets a directory. Work in it. Provide **module.py** with one callable `build(scene, state="field")` for direct use as `scenes.tide_gate.TOPIC.module` from Studio. Namespace packages are fine. Use relative imports. No import-time scene changes. `field` creates the intended component and `control` creates a physically useful fallback. Return a JSON-compatible dictionary describing the selected state. Never reset Blender, invoke a render, modify the world or import optional heavy packages from the integrated component. The component may add its own self-contained geometry, materials and collection. Name datablocks with the topic prefix. Each call runs once in a clean scene. A separate local runner may create a camera and lighting to verify the topic.

Read `scene.get("tideMood", "dawn")` as `dawn`, `day` or `night`. Light switches are booleans. Respect `tideStar`, `tidePilot`, `tideBuoys`, `tideBeam`, `tideCabin`, `tideNear`, `tideFar`, `tideWatch`. Use a second explicit day guard even if the group is enabled. No hidden helper light in the integrated model. Document any illumination approximation.

Write **report.json** only once there is something another session can use. Use the following shape, replacing the example values. Mark the module ready as soon as independently loadable. Continue your investigation and update status when verified.

```json
{
  "id": "air",
  "ready": true,
  "status": "verified",
  "title": "Short study name",
  "control": "What the control state contributes",
  "field": "What changes",
  "held": "What stays fixed",
  "result": "An observation with units or a directly observable test",
  "limits": "What the evidence cannot establish",
  "next": "The next discriminating experiment",
  "plates": [{"label": "Control", "file": "plates/control.webp"}, {"label": "Field", "file": "plates/field.webp"}],
  "sources": [{"title": "Original source", "url": "https://example.org/", "use": "Which claim it supports"}]
}
```

Local image paths are relative to the topic folder. Use two or more real plates at matched sizes with distinct labels. Include a concise README.md, quantitative ledger or inspection, citations near the relevant claims, reproducible source and a test. Keep raw EXRs, large .blend files, trial caches and logs outside the repository. Prefer `D:/Constellate-render-cache/TideGate/TOPIC/`. Start from the linked research in the [air](../../concepts/transport/AIR.md), [glass and water](../../concepts/transport/TRANSMISSION.md) or [light sources](../../concepts/transport/EMISSION.md) brief and [controlled bench](../../concepts/transport/bench/run.py). Read `../../AGENTS.md`. Query the Concepts catalogue for the visual need before design work. Run Studio’s status tool once. The new introductory records are being assembled, so a missing query can be real.

Use `cycles_device.configure(scene)` after factory reset or reopen. Use one device per pair, one short worker at a time and the shared GPU queue. No bypass or competing queue. Under load it can take minutes to reach a turn. Begin with calculations or small crops, save the most convincing tests, use additional resolution only where useful. No backend, network publishing, shared release edits, staging, commits, edits to others’ files or spawning more app sessions. The user expressly asks each session to use subagents where useful for preserving its reasoning context. Give them narrow research, review, design or numerical checks without overlapping writes or parallel heavy renderers.
