# The Tide Gate · experiment ledger

[Open the harbour](index.html) · [Working brief](BRIEF.md) · [Cross-study findings](synthesis/README.md) · [Agent handoff](synthesis/AGENT-GUIDE.md) · [Initial painting](art/first-light.png) · [Water and glass](art/water-and-glass.png) · [Prompts](art/PROMPTS.md)

The question is whether a crisp dawn, an open day and a navigable night can belong to the same working harbour. The gate must stay legible through sea smoke. A rider must be able to read an oil level and distinguish the submerged steps from the deep shipping channel. Compare one variable at a time before judging the combined view.

[Dawn](art/dawn.png) · [Day](art/day.png) · [Night](art/night.png) · [The prompt set](art/PROMPTS.md)

These are art directions. Fine details can vary between them. Use the fixed 3D assembly to assess individual sources.

## Ownership and evidence

| Study | Question | Initial evidence | Next comparison | Session |
| --- | --- | --- | --- | --- |
| T1 · Marine haze and sea smoke | Where do silhouettes disappear? | [Research](../../concepts/transport/AIR.md) · airlight, extinction, phase | Equal attenuation, different heights and angles | Local session |
| T2 · Broken cloud and planetary light | What lights the bank under the planet? | [Research](../../concepts/transport/AIR.md) · clouds, phase, rays | Same cloud, more scattering paths | Local session |
| T3 · Water paths and the tidal shelf | Where does the shelf give way to deep water? | [Research](../../concepts/transport/TRANSMISSION.md) · water, absorption, transmission, extinction | Shallow stones, deep channel, entering spring | Local session |
| T4 · Star glass, coatings and droplets | Do droplets and a coating hide the star? | [Research](../../concepts/transport/TRANSMISSION.md) · transmission, absorption, frost | Plain shell, controlled coating, lower-edge dew | Local session |
| T5 · The star and its stored light | Which nearby marks actually receive the light? | [Research](../../concepts/transport/EMISSION.md) · emission, fluorescence, afterglow, bloom | Actual spill, response and time after switch-off | Local session |
| T6 · Sight glasses and working fluids | Can we tell the fluids apart before reading the gauges? | [Research](../../concepts/transport/TRANSMISSION.md) · absorption, transmission, frost, water, emission | Two menisci, bubbles and a frosted pilot | Local session |
| T7 · Sheltered dust | Which flecks survive a new seed and disappear when the louvre shuts? | [Research](../../concepts/transport/AIR.md) · dust, particles | Same dry locker, aperture open and closed | Local session |
| T0 · Whole view | Can the sources be read separately? | [Interior lighting log](../chamber/INVESTIGATION.md) | Matched day, dawn and night plus a local-source isolation pass | Coordinating session |

## Lighting decisions

| Group | Place to look | Dawn | Day | Night | Isolation |
| --- | --- | --- | --- | --- | --- |
| Sun and sky | Upper right, broken reflections, long shadow | Warm grazing | High, cool fill | Moon only | Lock geometry and sky direction within each group |
| Star | Crescent scale inside the clear globe | Blue | Off | Blue | Compare scale behind star |
| Pilot | Oil, ruby filter and the caged work lamp beside the tubes | Warm | Off | Warm | Leave liquid levels fixed |
| Channel lanterns | Three graduated distances | Amber | Off | Amber | Compare lights with their reflections |
| Gate | Sea mist below the arc | Narrow beam | Off | Narrow beam | Compare one cone against the same cloud |
| Near light tower | Pale gold lantern at 123 m along channel | On | Off | On | Compare the pupil, shaft and distant mist |
| Far light tower | Blue-white lantern at 194 m | On | Off | On | Compare against the near light at a different bearing |
| Ferry | Cabin windows and wake | Warm | Off | Warm | Keep the vessel still |
| Observatory watch | Occupied arched windows under the copper domes | Warm | Off | Warm | Check lit panes against neighbouring dark panes and the telescope |

## Whole-scene decision record

Use this ledger for integration decisions. The T1–T7 reports and their local evidence belong to the individual studies. Their initial findings can change until the corresponding study passes its checks. The [controlled bench](../../concepts/transport/guide.js) is a separate line of evidence. A field observation does not revise the bench measurement.

| Decision | Evidence | Disposition |
| --- | --- | --- |
| Keep the dry hoist under the star | In the full geometry the stair, three buoys, gate pupil, both remote pupils, star, pilot and service opening all have clear sight lines from the inlet camera. | Keep the deck below the aperture. Inspect dust from a second camera on the axis of the locker. |
| Change the dawn bearing for the joint view | At 25° the aperture passes rays from the centres of 26 fixed flecks, all stopped by the right gate pier. At 22.5° the slot passes 31 and the harbour blocks none of those 31. Both tests use 8.2° elevation. | Keep the original 25° in standalone comparisons. Use 22.5° for the joint scene. Repeat the [ray check](bench/paths.py) after adding foreground fittings. |
| Preserve the clear-night control | The two remote lights are still distinguishable without a separate bank of fog. The first beams are weak against the sky and need testing against brighter moonlight. | Keep low sea smoke and a very light, broad offshore aerosol. Leave the local fog bank for a separate experiment. |
| Rework the first night proof | The meridians, cobalt pedestal and gate banner fall into near-black. Individual Cycles passes confirm both beams exist. | Try raking moonlight, a visible opal work lamp on the pilot feed, lit panes in the observatory and revised throws. Keep every local source off by day. |
| Keep the three lighting questions separate | A visible source, light landing on another surface and a brighter output after bloom can look similar. | Use scene-linear light groups, independent unlit scenes and a separate display layer. Exclude display effects from lighting meters. |

The sightline test traces one ray per flake centre to the centre of the solar disc. It skips pure volume boundaries and the flake mesh itself. This tests geometric access only. Cloud attenuation, partial solar visibility, fibre orientation and the sensor footprint still matter. The optical bench’s six strongest separated flake increases stay positive on a new sampling seed. Those measurements belong to the bench, not the harbour.

### Two assembly checks

The [solar probe](bench/solar.py) sampled 197 directions across the 0.65° sun for each of the 234 fixed lint positions. At 22.5° the centre of 31 flecks sees the centre of the sun. At least one sampled direction reaches 52 centres. Only 15 see every direction. Of 6,093 geometrically admitted rays, 3,369 cross the possible density envelope of billow 12. This is a conservative intersection count. It does not imply 3,369 opaque shadows. Raising the blind by 64 mm admits none. The 25° setting also admits none through the whole harbour. The [assembled locker study](bench/locker.py) uses the 22.5° setting. A flat reflection moves about 74 pixels left at a frame width of 1,600 when the sun moves from 25° to 22.5°.

The second night fitting keeps raking moonlight, the watch panes, the caged pilot lamp and distinct gold and blue-white lighthouse beams. The all-on linear-light preview differs from the direct 896-pixel print by a mean 0.39 display levels per colour channel on a 0–255 scale. The all-off preview compared to an independent lights-off render differs by 2.25, with larger errors on the cabin and water. Keep independent prints for judging the endpoints. [Layer construction](bench/layers.cjs) · [Control comparison](bench/validate-mix.cjs)

## First review of the seven investigations

The first controls establish useful effects. Each study has a particular question to settle before adopting changes in the harbour. The [cross-study report](synthesis/README.md) records the scientific interpretation. The decisions here concern which changes to use.

| Stream | What holds up | What the first assembly leaves unresolved | Requested proof |
| --- | --- | --- | --- |
| [T1 · Air](air/README.md) | Lowering the drift uncovers the cabin. Changing directionality alone changes contrast at matched transmission on one hull ray. | A continuous white belt hides the separation between the gate and the channel. The last stripe is near the resolution limit. | Repeat a closer crop with a new seed, the real boat and the actual gate light. Test a broken drift with clear intervals. |
| [T2 · Sky](sky/README.md) | A cloud can brighten the camera image while reducing direct light on the water. | The daylight billows partly merge into a white bar. A clear central ray can conceal partial interception of the sun. | Compare sculpted edges, two seeds and additional scattering events. Check the real glint and the whole solar disc from the hatch. |
| [T3 · Water](water/README.md) | With still water, contrast at the last tread falls to 0.059 from 0.140 at the first. Aeration changes the plume at a fixed wave phase. | Four steps look like one broad plane from the main camera. | Separate loss in water, glare and foreshortening. Check stronger edges and a clearer progression into the channel. Test concentrated sunlight separately. |
| [T4 · Glass](glass/README.md) | A thin film improved the test chart at two angles. Lower droplets leave its centre legible. | Right tick marks split at 35°. Reflective edges compete with the unlit star. | Compare cut positions on both edges. Test actual glass thickness and composition through the fitted shell. |
| [T5 · Star](signal/README.md) | Blue reaches both ivory marks, with the larger increase nearer the star. The dark test distinguishes prompt and persistent response. | Day facets lose their shape against the harbour. The luminous facets flatten towards white. | Recheck the marks through glass, inspect the pole ends, bound excitation through the glass and retain blue facet contrast. |
| [T6 · Fluids](fluids/README.md) | Both liquids have distinct levels without dye. Switching the pilot changes the light reaching both tubes. | Looking 30° left loses much of the aqua strip. The scale is hard to read at night. | Compare equal-power backings at three angles. Read the menisci and adjacent ticks. Test a measured liquid as a separate reference. |
| [T7 · Dust](dust/README.md) | A fixed dry compartment gives the shutter a real effect, distinct from wet spray. | The smaller flecks depend on sample seed and scale. | Check the same positions at different sizes against blanks, fine suspension alone and another seed. Repeat the shutter intervention in the full scene. |

Use the same frozen third fitting for cross-study trials. It has 230 objects and 684,770 base faces, four shelf levels, 521 rooted shrubs, 240 trailing vines and two additional ridgelines beyond the lights. At 1,024 × 576 all eight daylight local-light passes had zero radiance. Check that again after each adopted change. Keep an option separate until the combined view confirms its value.

## Second review in the assembled harbour

The fourth assembly combines the first proposed changes to the sea smoke, the cloud bank, steps, glass, jewel and gauges, plus six workshop fittings. Keep the third assembly as a comparison. The fourth uses the same camera, AgX transform, 36 samples, seed 1827 and five volume bounces at 1,024 × 576. On the GTX 980 Ti all eight daylight local passes still read zero. The change between assemblies identifies what to inspect. Use the individual held comparisons to assign causes.

| Study | Judgement on the new evidence | What follows from it |
| --- | --- | --- |
| [Sea smoke](air/reach/PROTOCOL.md) | The first broken bank uncovers the hull, base of the near tower and water between the two towers. The bright parts still stretch horizontally. The ordering of the smallest stripes changed on enlargement. | Compare the low banks with the same crop and size. Give the larger stripe test precedence when judging the medium. Judge readability separately at the inlet size. |
| [Sky](sky/README.md) | The lifted crown gives the gate breathing room. Its outline still looks soft and several parts share one diagonal. In the first layout 3,369 of 6,093 admitted rays from the locker crossed a possible cloud envelope. The 34 billows of the new layout give zero such crossings. | Test the second silhouette and high edges. Keep the lower sweep of the rings visible where practical. An envelope intersection is an upper bound on where density may occur. |
| [Water](water/ASSEMBLY.md) | Removing the volume loses the colour of the channel and scarcely brings the last band back. The revised finish is more useful. Four depths are still hard to count from the dock. | Keep the coloured water. Ask whether a change of orientation can expose the faces of the steps after refraction. Test [direct-light focusing](FOCUSING.md) separately, with the surface normals held fixed. |
| [Glass](glass/REVIEW.md) | The 55° shoulder restores 15 of 15 right ticks at 35° with the two side reflections. 60° gains no marks and competes with the droplet seats. The daylight centre does not acquire much contrast from moving the cuts. | Prefer 55° on the bench. Evaluate the return surface or a passive optical change through the actual shell. Leave jewel brightness to the signal study. |
| [Star](signal/README.md) | The new facets have a blue centre in the unlit view. The luminous version still looks small next to the scale. The wire ends stop 9 mm short of the inner surface. | Test a larger profile under a matched light budget. The [housing trial](retainers.py) fits a blind socket to each end. It keeps both the glass and the agreed 373 mm wires intact. |
| [Fluids](fluids/CARTRIDGE.md) | At 30° left the curve restores a large part of the aqua colour, with clear, dark graduations. From the front it reduces the round highlights on the small tube. The gas spaces look solid. | Retain the oblique improvement as a control. Test a narrower reflected line or a different passive treatment, keeping visibility of both gauges and their scale. |
| [Dust](dust/README.md) | The same 19 clear flecks survive a second resolution test at 720 pixels. At 360 pixels many small centres disappear. The full assembly confirms that closing the louvre dims a shaft much more than its surroundings. | Keep a separate close-up. Distinguish fibre size, fine suspension, sampling noise, the order of denoising and the angular size of the sun. |

### A sun that fits the mechanism

The sun is an extended source. Three paths matter here. A direct view comes from the inlet camera. A flat reflection comes from an eye mirrored below Z = 0. Rays entering the hoist follow a lower line and start at different points. The [sight test](bench/sight.py) counts how much of a 0.65° source passes the metal on each route, before accounting for mist, the moving sea or the cloud density.

| 197 directions per position | Original arm | Nested eastern arm |
| --- | ---: | ---: |
| Clear from the camera | 45 | 194 |
| Clear along the ideal flat reflection | 1 | 69 |
| Clear through the open slot across all fibre positions | 6,093 | 6,096 |

The second shape keeps the hinge, central pendulum, towers and dawn bearing fixed. It changes the outer reach, supporting rods and lower arc. All three spotlight axes still reach the water. A bright glint on a moving wave can survive even when the flat reflection is blocked. These counts give no estimate of the actual glint brightness.

The retainers use the glass mesh's eight triangles at each seat. They follow the shell with a nominal 40 µm allowance for bonding and leave 50 µm beyond the pointed wire. A mesh intersection test covers the actual wires, mounting caps and glass. These are geometric clearances in the illustration. No load or adhesive performance is modelled.

## Third review and transfer to the gate

The [eight shutter exposures](LOCKER.md) use the third assembly. The view and sources are identical within each paired subtraction. The [first release of the hoist viewer](index.html#detail=locker&marks=strips) lets the reader move from the shaft to the projected positions of [tuft 203](index.html#detail=locker&marks=203) and [tuft 132](index.html#detail=locker&marks=132). The full shaft loses 85.72% of its brightness. The control above it loses 10.77%. The 31 directly illuminated centres all dim in the first open versus closed comparison. The raw difference exceeds the 0.025 floor for 27 of them even under the closed blind. This calls for separating illumination from visibility. The [material trial](dust/TRANSITION.md) also finds that reducing the frame before denoising can erase many of the small points.

A second survey uses 997 directions per position on the fifth assembly. The nested eastern arc clears 984 sightlines from the camera and 348 from the reflected eye. Its predecessor clears 224 and 5. All 30,835 geometrically admitted directions from the locker clear the nested design. **Keep the new arm.** The small opening between it and the east tower admits the rising sun and gives the distant lanterns more space. The bearings, key energy and lighting rules stay fixed.

| Trial | Decision and reason | Remaining check |
| --- | --- | --- |
| Low drift | Carry forward the darker gap and the revealed blue hull. The far stripe is too small to judge solely from its inlet pixels. | Check the enlarged stripe and dark neighbour, then return to the inlet. Inspect the long pale streak directly behind the hull. |
| Tall cloud | Hold. A bright line crosses the upper lobe in the fifth assembly at dawn and night. In the 1,024 pixel draft it runs close to row 39, columns 872 to 917. | Reject a bank with a straight seam against the stars. A smaller clean alternative remains available. |
| Treads | Keep the revised colour and the close-up. The four mosaic bands separate in the [close view](water/ASSEMBLY.md). The last one still merges from the landing. | Reproject an alternative stair, check the tide staff, then judge the interaction with [wave focusing](FOCUSING.md). |
| Glass | The double-faced antireflection trial is promising. The strong satin treatment replaces leaf reflections by an opaque-looking grey circle. | Keep the crisp cuts and try a less conspicuous rear treatment. Inspect against the actual sky, star and mounting points. |
| Signal | Adopt the physical wire sockets. Keep the two matched through-glass views available. | Check the larger jewel against the scale with the true viewing angle. Separate emission, illumination of the ivory, and the excitation model. |
| Two filled gauges | Keep the oblique improvement on the marked sleeve. The amber still looks flat and the upper portions too solid. | Test whether a narrow highlight and a readable gas boundary recover the roundness while retaining legibility. |
| Dust | Keep the irregular distribution for the wide shot. Preserve the higher-resolution field study and the fixed aperture controls. | Compare the alternative distribution under the actual sun and check how much of the closed signal comes from powered sources. |

The fifth fitting's cooler reflected sky better separates the water from the copper. The western side of the signal and the deck have become too dark. The next fitting varies the sky behind the observer, copper return at the outlet, aerated wake, wetting of the oak and the reading-light enclosure. Compare each change against its matched control before attributing an improvement to it.

## Fourth review and a failed registration

The sixth working model uses the chamber with a 55° shoulder and two coated faces, the older clean crown in the clouds, a lower bank, the dressed outlet, weathered oak, a new pilot lamp and a brighter western sky. The first attempted lamp left its core 924 mm from its enclosure. I stopped that draft. The replacement shares the reader's actual transform. The [test](inventory/mantle.py) finds all 1,348 sampled vertices inside with 0.19 mm minimum clearance and no intersections with the guard or glass. These checks now run at assembly.

| Test available to inspect | Review | Decision |
| --- | --- | --- |
| [Shoulder and chart](index.html#detail=cuts) · [same change on the quay](index.html#detail=shoulder) | At a 35° turn, the 55° shoulder restores five missing ticks on the right. Eleven display pixels above 235 emerge near the daylight solar point. The original star keeps the same 0.154 edge contrast. | Keep the 55° shoulder. The real star and cliff need their own optical test. |
| [Night sight glasses](index.html#detail=cartridge) | At 30° left, the aqua colour difference in the a*b* plane rises from 18.6 to 39.0. Several walls and the oil surface still look flat. | Keep the wider rear source as a comparison. Check the gas space and highlights at fixed source output. |
| [Daylight](index.html#detail=spacing) · [higher eye](index.html#detail=count) · [low sun](index.html#detail=reversal) | The extra marks on each deeper step change the vertex count. The first host divided both garden meshes into equal quarters. That works for the eelgrass, but 40 of the 240 ceramic blocks received an adjacent level's transform. | Retain the failed trial. Recheck the affected locations and the revised crops before interpreting any small differences. The original isolated optical bench and the assembled fourth through sixth harbours generate the marks directly by course. |
| [The shutter](index.html#detail=locker&marks=centres) · [circuit isolation](dust/fit_light.json) | With the shutter closed, subtracting the empty fixture from the same 31 locations assigns 99.992% of their net signal to the natural group. The result remains 99.944% after linear reduction to 720 px. | The work lamp is a negligible contributor to these flecks. This experiment groups direct light, sky and natural bounce together. It cannot separate them. |
| [The arc and wake](art/dawn.png) | In the sixth draft the foot of the signal is brighter but the channel is pale, the hanging stream has straight edges and the cabin windows are too uniformly bright. | Check a smaller opening behind the eye, the falling water, window transmission and foil contact independently. Preserve the earlier geometry as controls. |

The [turned landing](water/TURNED.md) descends towards the observer. The [fitting](stepfit.py) records the generated vertices **before** each change of level and reverses the winding once. Its 48, 56, 64 and 72 blocks stay between offsets 0.218 and 0.334 m with at most 10.1 mm of relief. The sounding staff now stands at (4.20, 4.614) m, the bottom of its foot at −0.350 m. A 170 mm disc has 69.4 mm clearance to the inlay. The enamel markings turn 11.63° about the axis to face the inlet. The original builder and the simpler translated post remain available.

## Fifth review in all three dimensions

The [hanging arm](transit.py) and the [new cloud bank](sky/followup/README.md) now leave a clear interval from the tip to the first faint edge. The 39th row of the previous night shows a long dark seam. Moving two coincident walls of the volume boxes fixes it. I also flagged the much shorter dark interval around column 951 on row 58. There a single scallop has a gap in its density. The clear-sky comparison and a separate numerical probe of that scallop support it. **Keep the staggered bank** in place of the previous spire. The diffuse fringe at the tip of the tower is still worth checking in a larger print.

| Evidence | Decision |
| --- | --- |
| [Sea smoke against the wall](air/reach/WALL.md) | Hold the bank's total extinction fixed. The shorter curl uncovers the ferry. The two similar arches near the first lantern still look repeated. Check a change in spacing and keep the high-resolution band test alongside the original three-pixel reading. |
| [A flight facing the water](water/TURNED.md) | The four cobalt bands read cleanly from above at dawn. The original, wider flight had no forward face. Keep the turned stair, with the staff clear of the distant tower, and reserve judgement on the surface of each riser. Two clear steps and part of a third from the landing are insufficient. |
| [Which rays get through](index.html#detail=routes) | At the second step only 598 of 60,086 paths from the first dawn clear the gate and steps in both models. A simple change of attenuation on a straight ray misses 6,732 paths which clear after refraction. Keep the [path survey](FOCUSING.md#which-rays-reach-the-sun) distinct from the focusing map. |
| [Glass and its surroundings](glass/REVIEW.md) | Clear coated glass and a 55° shoulder protect the cuts. The cliff breaks up the jewel even with the whole shell removed. Try a [cooler abutment](bench/abutment/README.md) behind it while retaining the two foliage edges. |
| [Interior star](signal/README.md) | The longer kite tips improve the silhouette at harbour size. The ivory sees less local blue than in the smaller bright prism. Wait for the emission and scale measurements before adopting a balance. |
| [Pressure gauge](fluids/CARTRIDGE.md) | The curved backing rescues the aqua column when seen from the right at dawn. A flat bright area still fills the upper half. Keep the scale and inspect highlights at a second angle. |

### A lamp has to illuminate something

In the seventh working night the moving lamp itself reads clearly. The [arm test](bench/bracket.py) places 246 of 436 rope samples in at least partial view of a uniform globe, up from 89. The corresponding change on deck is from 284 to 515 of 1,030 common samples. This geometric test omits the opal. The [actual shaded fixture](wick.py) leaves much of the rope in shadow. One region on the rope near the right side of the drum receives about 0.001 units of linear luminance from Pilot and 0.055 from the natural group. The flowers below the stem also receive little light. These comparisons motivate testing the direction of the lamp before increasing its output.

The first open, downward plate intersects an arm hinge and passes 717 of 8,658 unobstructed straight segments to the lint centres. **Reject it.** The [louvred shoe](iris.py) has three 5.2 mm apertures and 10 mm deep internal stops. The [fit test](bench/deck.py) at 177 positions on the three faces records zero clear paths to the 234 lint centres, all 41,418 tested. Only two locating pins touch the bracket. No light face intersects it. Parts of the lower aperture reach 280 of 436 rope samples, 97 of 534 planting samples and 321 of 1,058 deck samples. These are geometric sightlines. The treatment assigns 24% of the existing bare area times radiance to those downward slots. The total changes from 0.500226292 to 0.500226300, within the rounding of the material inputs. This says nothing about light lost inside the fitting. Keep the control with the same shoe closed and the full output in the original mantle. Day switches both off.

The [landward canvas](windbreak.py) is a separate passive treatment. It never enters the inlet camera. With the whole scene in the way the sail presents 5.05 square metres to the rising sun, 7.66 to the higher sun and 1.00 to the centre of the moon. A first test of twisted quad centres reported false self-intersections. The revised check uses centres and areas of both actual triangles. Judge reflections on the globe, lit brass edges and any unintended loss of sky on the deck.

The [new cabin](bench/launch/README.md) separates four patches of cabin light and preserves a blue roof. It leaves a weak reflection at night. Check that against a modest increase in light from the box faces. The [falling sheet](bench/spring/README.md) opens a view of dark stone through its lower third, but the tips disappear before they meet the rebound in the print. Try the [aerated lip and foot](bench/whitewater/README.md) and [new ferry wake](bench/turnwake/README.md). Their silhouette and contact checks are useful prerequisites. The finished decision needs the actual scene.

## A blind reading of the dry locker

28 December 2026, 04:41 UTC. I saw the four lettered prints at 360, 720 and 1,440 frame widths, in that order, before opening the correspondence key. This is one observer's inspection. I already knew that a smaller display lost points in one treatment.

* **At 1,440** I pick A and C for the harbour. The pale fleck just to the left of the knurled wheel changes the apparent depth. A small pair above the middle looks unlike the short fibres in shadow at the left. The empty interval through the middle of the beam belongs to the same image. In B and D the points across that gap read more evenly spaced.
* **At 720** I still like the larger fleck in A and C. B and D are easier to trace through the central stretch. I would use those for a demonstration of where motes sit.
* **At 360** I would pick B and D for the small demonstration, with low confidence. A few central points help to continue the trail into the lower half. At a glance the image reads primarily as a shaft in all four cases. The tiny differences do not justify trading away the range of sizes in the large view.

I would keep one full-size physical arrangement in the harbour. A second arrangement for studying reduction needs its own label. Changing size should never silently swap the underlying geometry. The [four studies](dust/blind/index.html) retain the blind labels.

After the vote, the [key](dust/fit_key.json) identified A and C as the original sizes, B and D as the narrower range. Keep the original in the physical assembly.

## Sixth review · the light that reaches the observer

The original paintings and the first controls remain intact. The small variations below have their own frozen hosts. Compare only the indicated pairs. The eighth harbour is a joint fitting, so a change between complete harbour frames cannot be attributed to one component.

| Study | Inspection and decision |
| --- | --- |
| [Sea smoke](air/reach/WALL.md) | The tucked left curl opens the space behind the mast. The pair of equal arches against the first lamp looks mechanical by day. Try the more widely spaced right roll. The night tint alone conceals the repetition. |
| [Broken sky](sky/followup/README.md) | The first crest passed 81.7% just across the shared wall where the integrated density predicted 44.9%. With the repaired boundary the observation and prediction are 44.91% and 44.93%. Accept the repair. Try smaller pockets of blue shadow on the lower edge, keeping the repaired silhouette as the control. |
| [Stone and mosaic](water/REGISTRATION.md) | All four affected prints have registered replacements. The largest change in signed display contrast is 0.00028. The [facing steps](index.html#detail=turn-day) give the viewer vertical surfaces. I can count them [from above](index.html#detail=turn-shelf). The second [dawn reflection](index.html#detail=turn-dawn) still breaks up. [Indigo returns](water/SMALT.md) darken all four faces in the trial, with the same three clear strips out of ten. Test the reflected view separately. |
| [Glass](glass/REVIEW.md) | Clear coated glass restores 15 marks per side at 35°. At the 22.5° bearing the outer bevel adds a narrow glint without changing the displayed edge contrast of 0.425. Reject the two-bevel alternative with its extra split profiles. Test the single outer return in the complete fitting. |
| [Jewel and ivory](signal/README.md) | The [abutment](bench/abutment/README.md) finally clears the leaves from behind the jewel. Keep the two separate ivory marks. The change on the printed ivory also depends on the warm metal beside it and the sampled natural light. Check with the actual light groups. |
| [Hydraulic levels](fluids/CARTRIDGE.md) | The curved backing brings both colour readings back in the oblique dawn pair. A flat bright area fills each gas space and the bubbles look dark along the edge. Hold the cartridge shape while testing the passive sleeve against it. |
| [Locker](dust/APERTURE.md) | **Accept the investigation.** At matched angle and area the same 26 locations out of 31 pass after reduction. The original 27 → 8 result reflects different area units. The [two seed pairs](index.html#detail=lint) and [quarter-width prints](index.html#detail=lint-small) ask a separate local contrast question. Keep the irregular sizes at every harbour width. |

### Fitting the light on the landing

The eighth model gives the star a quiet plane of blue stone behind it. Retain the cooler wall and the collar. The pale rebound at the outlet gives the falling sheet a convincing end. Reject the smooth white dome on the left of the lip. It covers the thin dark wet edge and resembles snow. Keep the foot in the next trial and break up the crest.

In a 43 × 43 patch of night water at (611, 418) the new cabin gives 0.01199 linear Y against 0.03873 from the natural group. The windows themselves still read separately. The [next test](bench/cabin/README.md) compares raising them to allocating part of the same increased source budget to four concealed outlets. Inspect the channel reflection before choosing a variant.

The first row of downward opals on the [shoe](iris.py) reaches the stem and part of the coil. It misses the flowers. The [separate facet check](bench/visor.py) finds just **one of 72** visible flower positions with a direct route through the slots. The earlier total of surviving garden samples included leaves. Direct light for the flowers needs a different outlet above them.

### Reflected and transmitted sunlight

The [four dawn exposures](index.html#detail=length) change the effective loss on the shorter path. The deepest two steps respond by less than 0.005 display levels on average. A [new direct light study](bench/sunbed.py) tests intervening crests, the gate, nearer steps and the loss in water in sequence. A [crossed analyser](GLARE.md) examines a different leg, from the water to the observer. Keep the original 22.5° dawn bearing as a reference while testing the neighbouring openings.

## Seventh review · the ninth harbour

Model 9 is a diagnostic exposure. The four yellow bars under the cabin are the reason to keep it. The model also brings the new wet crest, ridge, deeper blue stair, shoulder bevel, star and side openings together. All eight daylight groups were exactly zero in the combined 1,024 × 576 render. At night the near and far ivory sites received 0.20253 and 0.09915 in the blue channel from Star alone. The 2.04 ratio uses the projected 2,048-wide sites on a half-width view, so nearby sites can share a sample.

| Part | Judgement on this view |
| --- | --- |
| [Sea smoke](air/README.md) | Prefer the wider D curl at the wall. It relaxes the repeated arches. Check whether the white tube behind the first lantern can break up without losing the ferry edge. |
| [Clouds](sky/README.md) | Keep the repaired ledge. The lower bank still has a broad pale interior. A trial with smaller blue pockets needs the same opening, including the edge of the disc. |
| [Stairs](water/APPROACH.md) | **Accept the registered position and the indigo faces.** Better separation [from above](index.html#detail=indigo-close), still only three of ten strips from the [dock](index.html#detail=indigo). Reject the [nearer flight](index.html#detail=approach) which loses 24 shared columns. Test reflecting a real shelter. |
| [Globe](glass/README.md) | Keep the outer return bevel, provisionally. A bulk substitution must survive its own thickness control before it can stand for a change of material here. |
| [Star](signal/README.md) | Retain the kite and the quiet background. A dark point is still easy to lose against the glass by day. Require a stronger daylight edge without disguising the near and far light response. |
| [Fluid gauges](fluids/CARTRIDGE.md) | Reject the dense sleeve. The lighter one brings the foot back but has a continuous bright stripe and dark holes near the lip. Compare the plain and curved insert before replacing the arc. |
| [Dry locker](dust/APERTURE.md) | Retain the irregular fibres. The locker remains separate from the sea-spray test. Check new near lights for stray paths into the air volume. |

### Two hidden sources

Choose the [three recessed ovals](index.html#detail=launch). They lift Cabin's contribution on the small patch by 65% relative to windows alone. The four slats lift it by 286% but also produce a 13-pixel bright run along the lower hull. Reject this version even though every tested source position is directly hidden. The reflected source is still visible.

Keep the [lamp's side apertures](index.html#detail=petals). Their outlet accounts for 8.5% of the original source and the lower slots for 24%. They light enough of the flowers to warm the left edge, while reaching none of the 234 fibre centres directly in the sampled test. They leave the planks too dark. The [landing board](LANDING.md) is a separate candidate with a second broad source on the same circuit.

The [six openings at dawn](SUNLIGHT.md#which-opening-should-the-sun-use) explain why seeing the whole sun need not brighten the submerged steps. The 21°, 6.8° opening more than doubles the power delivered to the stone. The 21°, 8.2° opening admits less reflected glare on a level sea. Keep the two separate until viewed together.

## Eighth review · the tenth harbour

The tenth fitting replaces the four slats under the hull with three recessed ovals. It adds a terrace above the fall, a narrower double wake, a curtain of brighter broken water, two small lights under the cleat and the departure board opposite the instrument. The fitted sky bank, passing air, four measured steps, glass bevel, star and gauge cartridge still have separate controls. These are inspection prints at 1,024 × 576, seed 1827, 40 samples, five volume bounces. All eight local light groups were exactly zero in daylight.

| Evidence | Decision | Remaining risk |
|---|---|---|
| [Rope and flowers with the board switched separately](index.html#detail=departure) | Keep the board. The flowers gain 9.9 display levels. The inside of the locker gains 0.03. | The wood still needs a glint. The cleat gives a small one. Hold the isolated test before deciding its strength. |
| [Sea smoke against the cliff](index.html#detail=bank&marks=bank) | Prefer the low bank F in daylight. Positive light close to the cliff base rises from 12.8% to 34.0% of the measured change. The V at the end of E is gone. | Keep D as the three-hour control. Check F under the dawn arch and the blue gate shaft before accepting the transfer. |
| [Shade above the stair](index.html#detail=shelter) and [shadow below the gate](index.html#detail=airship&marks=mist) | Reject the survey airship. The same six strips out of ten separate at the stair. Its shadow cuts raw light by 29.3% in the selected mist patch. | The airship experiment uses model 9. Leave the geometry and chemistry alone for the submerged lantern test. |
| [Lamp, buoy, tower and star](index.html#detail=lens&marks=lamp) | Keep the [camera effect](LENS.md) as a separate user control. Leave it clear on entry. My preference is 4% at night. | At dawn the solar reflection lifts the reading beside the marker by 42 levels at 12%. The daylight circuits must stay off through every lens. |
| [Ivory below the glass](index.html#study=signal) | The same near and far positions on the ivory receive 0.19759 and 0.10140 in Star blue at night, 0.21097 and 0.10128 at dawn. The night ratio is 1.95 and the dawn ratio is 2.08. | A bigger halo changes almost nothing outside the star. Test a smaller, hotter central cut while watching the receiving ivory. |
| Ferry and waterfall | Keep the shape of the new wake. Try a short, rising fan at the four points where the boat meets the sea. Thin the three white ribbons in the middle of the fall. | Inspect the feet, the lower froth and the upper cut separately. The changes to the cliff and the shore lights entered this version at the same time. |
| Wet edge of the landing | Try one narrow dry edge behind the four submerged depths so the eye has a reference for the waterline. | Reject the addition if it darkens the lower steps appreciably or masks the staff. Preserve the four depth readings and view. |

### Two routes to the same stone

Hold the first diffuse replacement experiment out of the main harbour. In a separate CPU reading of a 64 × 28 area in the 21°, 6.8° close view, excluding the direct sun raised average linear Y from 0.14579 to 0.16010. The isolated sky increased by 0.01437. The sun fell by only 0.00005. The added local circuits hardly changed.

A [two-card control](bench/uniform.py) with the same sky and twelve amber emitters reproduces the effect. On clear glass with straight transparent shadows, the sky group averaged 0.37952 at the ordinary card and 0.46337 at the excluded card. With the same bent return paths and no transparent shortcut it was 0.25751 and 0.25752. A constant sky hid the problem. The original direct-only calibration remains useful for checking the map and its coordinates. It does not validate the separation in the complete scene.

## Ninth review · finding the sun

I prefer 21° at 8.2° for dawn. In the [four equal-exposure views](index.html#detail=passage&marks=stone) this admits the most daylight to the steps of the two higher suns, with the fewest near-white pixels on them. At that bearing the eastern arc crosses the sun. An open brass sight in the arc lets the pilot see the solar disc through it. The two controls keep the very same sun. The first [dry locker](LOCKER.md) remains at 22.5° with its original gate and its own fibre count.

| Observation | Decision | Check that remains |
|---|---|---|
| The [broken fall](index.html#detail=coast&zoom=fall) shortens a bright streak of 106 rows to 53 by day. At dawn and night the same test gives 47 and 51 rows. Brightness at the lip changes by less than 1%. | Keep the interruptions in the sheet, the four low fans behind the foil boat and the terrace. The [coverage test](BREAKWATER.md) found no sampled spray on the runners. | Separate the rear sail from the cliff once the open water is settled. |
| [Lower right bank in the dark](index.html#detail=drift-night&zoom=lamp) and [the same inlet at dawn](index.html#detail=drift-dawn&zoom=foot) | Accept F across all three hours. At the near tower the right flank gives up 0.052 stops by night and 0.006 at dawn. The beam and buoy still read. | The transfer holds the former dawn. Check all new light paths at the final angle. Keep the high fog out. |
| The first landing at right breaks the surface. Its 405 faces take up barely 0.17% of the view and its pale edge hides against the reflected sky. | Test a more substantial descent into the sea. Preserve the four submerged depths, the staff and the waterline. | A closer pair of treads must still leave the pilot a view of the buoys and reflections. |
| The sky change reappears on the two laboratory cards with the light tree enabled and transparent shadow paths. With the light tree off, our two patches on the actual step now have the same sky Y of 0.111663. | Reject the baked replacement as a harbour lighting mode. A separate [path count](bench/partition.cjs) on clear water recovers 0.09453 through histories including both diffuse and transmitted rays plus 0.07995 through the rest. The same geometry with no transparent shortcut returns 0.08279 in total on the same card. | Path counters cannot identify the particular interface just by the number of transmissions. Keep the isolated direct-only calibration and the signed differences. |
| The [first bore](bench/aperture.py) admits 2,049 of 2,049 sampled solar directions instead of 575. The ideal flat-water reflection stays at 277. | Test the new sight in the actual day, dawn and night views. It gives the arm a timekeeping function that also reads at the scale of the whole picture. | It changes fibre illumination at 22.5°. Compare with the solid arm at 21° before drawing conclusions. |

## A blind reading of the globe

I looked at the four equally framed, unlabelled prints for each hour, then enlarged the outer right edge for the two closest day and dawn choices. I recorded this judgement before inspecting the key, optical readings or the other assessments. Letters belong only to their own hour.

| Hour | Preference | What decided it |
|---|---|---|
| Day | C and D, effectively tied, small preference for C | I can read the pale crescent and the star together. The garden and stone soften behind the upper rail, and a little blue remains in the lower right. The right glint high on the bowl is pleasant in both. I cannot reliably separate the two at normal size. A and B make the garden compete with the top of the star. |
| Night | A, then C | A has a lovely small point of moonlight at the foot of the crescent. It describes the glass without spreading across a tick. The interior stays blue and quiet. C has the same depth but loses the point. In B and D the sharper wall and rear upright pull my eye right. |
| Dawn | B, then C | B has a white catch on the right, just underneath the dark crossing rail. Its scale is small enough to leave the centre to the star. The soft backing is a better partner for that cut than the busier texture in A. D looks a little pale. |

I would choose a common build that best preserves the quieter interior and those two tiny glints. Keep the deliberate sharpness of the scale. The remote landscape may blur through it. Do not select different cuts for different hours.

### After opening the key

All twelve PNG hashes match. In my reading the two cool backs lead at each hour. Day C and night A were the 0.080 cool rear alone. Day D, night C and dawn B were that same treatment with one return bevel per octant. The two other reviewers favoured the less prominent glint of the clear options at night. We agree about the paired cut at dawn and the benefit of the quieter background by day.

**Keep the paired build through all three hours.** On the same model-9 daylight exposure, the average luma difference immediately across a point of the jewel went from 6.1 to 21.1 on a 255-level scale. The mean blue minus red just past the points went from 58.9 to 76.8. The sharp upper garden retains about 74% of its original texture amplitude. The 11-pixel east return at dawn peaks at 255 with the bevel, compared to 153.3 on the cool rear without it. That small patch needs a separate sightline check at the new 21° sun with the right-hand meridian installed.

[Run the blind test](glass/blind9/README.md) · [Paired builder](glass/cool_return.py) · [Original 55° shoulders](index.html#detail=cuts)

## Tenth review · what changes in the wide view

The [thirteenth assembly](index.html#view=harbour&mood=dawn) brings the cool globe, clock, paired light strips, new berth, adjusted ferry, timber and shoulder of the gate into a single frame. At 1,024 × 576 it uses 316 objects and 1,267,097 base faces. The light comparisons below keep their own cameras, earlier assemblies and exposure settings. I used the wide views to judge how the decisions sit together. Several things change at once between assemblies.

| What I looked at | My decision | Remaining limit |
| --- | --- | --- |
| [Brass sight](SIGHT.md) | Accept the 21° bearing and 8.2° elevation with the opening bored in the eastern arm. All 107 disc pixels now clear the print threshold, up from 38. The projected treads retain 106 near-white pixels. All 2,049 geometric sun samples clear the bore. | The directly lit fibres are the same with and without the bore at this bearing. The old 22.5° locker count belongs to its original arm. Recheck access after fitting all hardware. |
| [The three globe comparisons](index.html#detail=globe-dawn&zoom=eastreturn) · [new angle](glass/aim12/README.md) | Keep the 0.080 cool back, one return in each octant and the [shifted meridian](bench/bow/README.md). The new dawn still gives nine bright pixels on the return. The night paths clear the trim. All 360 contact edges of the droplets remain. | The night check at the new angle was geometric. The complete night print is a separate observation. I can still see the ivory divisions and the point beneath the rail. |
| [Mooring and trim](bench/causeway/MOORING.md) | The buoy in the twelfth fitting appeared to rest on dry tile. Shift the whole station 2.34 m right and 4.70 m out. Use the curved return. The surveyed gap holds water across all 1,445 tested centres. At night the new image shows the warm reflection between hull and step. | Moving the lamp away costs 41% of its projected luminous area. It still appears larger than the middle one. The far stripe remains vulnerable to light scattered along the tower beam. |
| [Ferry and wake](bench/outboard/README.md) | Keep the move 0.36 m right and 1.45 m out. The sails project against darker stone, the wake separates from the spring, and the 100 wet surfaces still meet the sea. | The wake has only 2.5 pixels of clear water in this view. The distant cliff still backs part of the sail. Recheck the runner glints at print size. |
| [Timber and rope](bench/wetfoot/README.md) · [two light strips](index.html#detail=cleat&zoom=lip) · [lit dial](index.html#detail=clock&zoom=gold) | Keep the wet facing, bound free end and raised brass lip. Keep the two downward strips on Pilot and the dial on Watch. On cupped oak the 95th percentile below the cleat reaches 166 display levels. | The dial glint falls from a mean of 46 to 42 with the change in finish. I prefer the broken reflection. The contact repair covers the free end. Some earlier contacts elsewhere on the pier remain. |
| [Underwater lamp](index.html#detail=inspection) · [two powers at dawn](index.html#detail=inspection-dawn) | Keep the louvred fixture, full at night, dark by day. The centre of the deepest course rises from 40 to 72. Its hood restores a dark line across the risers. | The opening hour changed since the lamp trial. Compare powers at 21°. The top step still vanishes over part of its width. Test a patch sheltered from short ripples and keep the larger moving surface. |
| [Natural light and eight local circuits](index.html#view=harbour&mood=day) | Every daylight pixel in each local pass is zero in both assemblies. In the thirteenth, Star blue on the predicted near and far ivory sites has ratios of 2.1005 at dawn and 1.9589 at night. | These are measurements of a selected source on the projected sites. They do not prove fluorescence or describe the overall colour difference. |

### Which waves hide the stair?

I looked at the [two sets of four shuffled water cards](D:/Constellate-render-cache/TideGate/water/lee/cards/) before opening their key. I knew from the water session that two reviewers could not count all four and one slightly preferred a 20% taper. My labels were still concealed, so this is a check on the picture with that context.

I prefer 1B, with 1A close. In 1B the top of the wet tile seems to continue in a broken line below the staff. I see one strong blue return along the lower edge and a weaker one through the middle. In 1C, broad ribbons look like melted glass. For the second set I prefer 2D with 2C close. 2B repeats the unconvincing ribbons. I cannot follow four whole steps in either set. None wins on this test alone.

The [key](D:/Constellate-render-cache/TideGate/water/lee/cards.json) showed two arrangements of the same four prints. I verified the eight file hashes. 1B and 2C were the original. 1A was the directional taper and 2D the reduced patch. 1C and 2B were the same view with no short waves. I strongly reject removing that band completely. My preference switched among the remaining three. Keep the existing moving surface and read the four courses from the [closer camera](index.html#detail=indigo-close). The [separate optical analysis](water/lee/METHOD.md) helps explain why removing small ripples still leaves the larger distortions.

### Which path survives calibration?

The [flat card test](MANIFOLD.md) rejects the manifold caustic approximation for the absorbing sea. Moving a small lamp away from the pool changed the attenuation with the light path in air. The CPU and GPU agree on the failure. In the [wide comparison](index.html#detail=crossing&zoom=flight) the original refracting surface keeps a deeper blue channel. Keep that surface. The separate [calculation of incident sunlight](SUNLIGHT.md) remains the basis for quantitative conclusions about light at the steps.

## Far-channel fog · parked

The low water mist and the waterfall spray stay in the clear-night control. A separate elevated bank between the light towers is a later test. Confine it to Y = 137–178 m, with a feathered top between Z = 9 and 14 m. Keep both tower heads and the moon unchanged. Meter the nearby tower, distant pupil, beam and an unlit adjacent patch. Check the density that reveals the beam against the density that erases the tower. Do not bake this extra fog into the base image.

## What remains open

A star that appears bright has not yet demonstrated fluorescence. A coloured edge can come from the medium, the interface or the lighting. A pale ribbon on the water can be reflected sky, a suspended plume or mist above it. For each question keep a control, the held quantities, the observation, its limitation and the next check. Only reproducible topic reports enter the joint review. The [bench definitions](../../concepts/transport/guide.js) keep the first tests separate from their applications here.
