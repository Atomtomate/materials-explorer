# Why did the step brighten?

[Compare the five exposures](index.html#detail=return&marks=patch&zoom=patch) · [See the direct ray calculation](SUNLIGHT.md) · [Trace the upper faces](incident.py) · [Ledger](LEDGER.md)

**Decision.** Keep the independent maps as measurements of incoming direct light. Reject the attempt to add them to the assembled harbour using a light-link exclusion. Removing the sun from a list of receivers still leaves light from that sun on indirect paths to the camera. In one configuration it also changes the measured sky.

## A camera, a source and four stones

The frame is the ninth harbour seen from the lower stair camera. The sun is at 21° across and 6.8° up, angular diameter 0.65°. The four depths are 14, 35, 61 and 93 cm below mean water. We used the same quiet waves throughout. The surface normally lets a shadow query pass straight through at 81% transmission. A camera ray still sees refractive glass. This approximation gives ordinary lighting calculations a route through the water. It omits the change in direction and can coexist with another route through the glass.

We separated the same 866 upper faces in all versions. These are the limestone, cobalt rim, star rule, dark edge and tally surfaces. The five geometric selections use 12 materials. In the exclusion test, the sun omits those five selections from its receiver list. In the map test, each selection also returns a precomputed diffuse term from [the independent ray survey](bench/sunbed.py). We multiplied incident RGB by diffuse colour and the non-metal fraction and divided by π. The baked term uses an emission closure with direct emitter sampling disabled. It can still enter the image through later scattering events.

The **straight** and **bent** names below describe the treatment of shadow rays at the upper interface. In the bent case the shortcut is absent. Roughness, bulk absorption, scattering, the glossy filter, the five volume bounces, the scene and all practical lamps remain fixed. A remaining light path may involve several scattering events.

| Region | Pixels | Straight | Exclude sun | Add map to exclusion | Bent | Bent with exclusion |
|---|---:|---:|---:|---:|---:|---:|
| 14 cm | 4,722 | 0.17834 | 0.18549 | 0.19383 | 0.13253 | 0.13253 |
| 35 cm | 15,620 | 0.15380 | 0.16968 | 0.17847 | 0.11680 | 0.11680 |
| 61 cm | 18,137 | 0.12021 | 0.13325 | 0.13557 | 0.08957 | 0.08957 |
| 93 cm | 18,493 | 0.09602 | 0.10485 | 0.10531 | 0.06886 | 0.06886 |
| Second-step patch | 1,792 | 0.14737 | 0.16201 | 0.17707 | 0.11394 | 0.11394 |

The entries are means of the raw combined linear Y at the camera from CUDA, 896 × 504, 64 samples, seed 1827. The masks bend camera rays at a level sea and leave a margin at each edge. They are the same apertures throughout. Moving water can displace the apparent edge. Their values cannot be compared directly to irradiance at the actual stone.

With the shortcut removed, the four steps lost 18.27, 16.26, 15.39 and 14.26 display levels respectively. The exclusion then changed mean absolute raw Y by **less than 0.000000003** over each step. The first pair initially fooled us. We expected a loss when we excluded the light. The opposite happened.

## Which light changed?

A CPU repeat in the packed scene isolates the same 64 × 28 area on step two. Its top left is at (256, 120). We placed the directional source alone in a new light group. The remainder of Natural contains the analytic sky and, when enabled, the baked material return. The eight local groups are included in the total. The CPU run uses 80 samples, so use the paired states within this table.

| Receiver | Spatial light tree | Total Y | Sky and material Y | Sun Y | Local Y |
|---|---|---:|---:|---:|---:|
| All | On | 0.145786 | 0.127552 | 0.015767 | 0.002467 |
| Omit five tops | On | 0.160103 | 0.141923 | 0.015713 | 0.002467 |
| Omit and add map | On | 0.175125 | 0.156945 | 0.015713 | 0.002467 |
| All | Off | 0.130667 | 0.111663 | 0.016560 | 0.002444 |
| Omit five tops | Off | 0.130622 | 0.111663 | 0.016516 | 0.002444 |

Excluding one remote triangle instead of the five tops reproduced the first row to within 0.0000001. The exclusion raised sky Y by 0.01437 with the light tree enabled. Sun Y fell by just 0.00005. The material return then added 0.01502. Disabling the spatial light tree removed the sky difference in this pairing. That also changes the estimator. This small experiment cannot determine which absolute sky level is correct.

## Reproduce the boundary on a simpler scene

Two adjacent coplanar cards, an orthographic eye and one sun let us change the receiver list without a whole harbour. Each aperture spans 48 × 48 pixels. In the table, Δ is the excluded card's sky Y minus its neighbour's. The two columns for each liquid differ only by access to straight shadow rays. The clear case has an interface and no participating volume. The coloured case uses the actual inlet coefficients.

| Test | Clear · straight | Clear · bent | Inlet · straight | Inlet · bent |
|---|---:|---:|---:|---:|
| Directional sky, amber panes, tree | +0.08385 | +0.00001 | +0.06665 | −0.00019 |
| Both cards receive sun | −0.00296 | +0.00001 | −0.00219 | −0.00019 |
| No amber panes | +0.09158 | +0.00123 | +0.07431 | +0.00160 |
| Spatial tree disabled | −0.00329 | −0.00041 | −0.00340 | −0.00035 |
| Constant sky | −0.00017 | −0.00017 | −0.00033 | −0.00033 |
| First test, second seed | +0.07878 | −0.00492 | +0.06381 | −0.00284 |
| Tree disabled, second seed | −0.00627 | −0.00370 | −0.00327 | −0.00139 |

The repeat used 126 samples and seed 954. The other group used 80 and 1827. The twelve amber panes are dispensable for the effect. All four positive cases in this nine-configuration survey shared the directional world, an exclusion, straight shadow paths and the light tree. The change drops below 0.007 when we remove any one of these conditions. That is a result for these scenes on Cycles 5.2.6 LTS. It does not establish a general cause inside the renderer.

## Which routes still carry sunlight?

A separate [probe at the directional light](bench/sunprobe.py) accepted paths that had at least one diffuse and at least one transmission event. A second probe accepted the exact complement. A third admitted everything. We measured the same pixels and checked the sum. There was no exclusion. Both cards received sunlight. With a clear interface and no shortcut, essentially the entire key contribution passed the two-counter test. Enabling the shortcut roughly doubled the signal.

| First card, seed 3187, 64 samples | Sun Y | Both events | Other paths |
|---|---:|---:|---:|
| No water | 0.10077 | 0 | 0.10077 |
| Clear, shortcut | 0.17448 | 0.09453 | 0.07995 |
| Clear, bent | 0.08279 | 0.08279 | 0.00000 |
| Inlet, shortcut | 0.11284 | 0.07366 | 0.03918 |
| Inlet, bent | 0.06196 | 0.06102 | 0.00094 |

These counters measure a path history. They cannot identify a named piece of glass, the first point on the step or the order of previous events. The unfiltered and filtered light computations also retain a glossy filter. Removing the straight path does not turn a short render into a converged physical reference.

### The same test on the harbour

The two counters also partition the sun on the second-step patch after removing the transparent shortcut. A separate CPU replay in `account-3` used the same packed scene and `--cases bent cross rest rebound`. The unfiltered sun Y of 0.011964 separates into 0.009493 with both preceding events and 0.002470 on the other paths. Before rounding, the difference between the sum and the original mean is less than 0.000000001. All three have sky Y of 0.097768 and local Y of 0.002440. This is a useful diagnostic because everything outside the sun group stood still.

Adding the diffuse map to the complementary selection raised total Y from 0.102679 to 0.117701. The original, unfiltered total is 0.112172. The diagnostic would remove 0.009493 and put back 0.015022. They are different quantities. One represents a family of paths and the other estimates a single diffuse event on the specified receivers. Keep this experiment outside the production shader. Run [account.cjs](bench/account.cjs) on these four states and [partition.cjs](bench/partition.cjs) with `--patch` to check the original EXRs and both card apertures.

## What passed, and what to do next

The [calibration](bench/standard.py) used a plane, known albedos, no sky and no indirect return. CPU at 8.2° and 37° and CUDA at 8.2° all stayed within 0.0000005 in mean RGB by patch. The deliberately doubled control showed the failure we were looking for. After reopening the packed harbour, all 327,680 map texels read back exactly, including the 148,953 occupied samples. That establishes the units, registration and packing for this limited application. The assembled scene exposes the remaining path ambiguity.

For a replacement, identify a path that leaves an actual horizontal receiver, crosses exactly the specified water roof once and reaches the directional source. Replace only that diffuse component. Check mixed glossy, glass, sky and volume paths independently. A light-group subtraction from the finished image or a transmission counter alone will discard valid paths. Until that distinction is available, show the ray map beside the rendered view. Keep the optional shortcut clearly identified on any print that uses it.

### Evidence and replay

Archive roots below are relative to the joint render cache. The scripts use hashes of the matching inputs, including the original EXR passes. Run the scripts from the Studio directory. Use a fresh cache for rerenders and a GPU lease for normal images. The CPU rows are independent checks of numerical behaviour.

| Set | Reproduce and inspect |
|---|---|
| `standard-1` and `standard-2` | [Calibration](bench/standard.py) with `--cpu --angles 8.2 37` and GPU with `--angles 8.2`, then [read the chart](bench/standard.cjs). |
| `lightmap-1` | [Exposure driver](expose.py), ninth fitting, `dawn --view shelf --dawn-key 21 6.8 --samples 64 --bounces 5 --width 896 --focus ripple --spectrum quiet --groups`. Pass the quiet 21°/6.8° map with `--incident` and use each of `--return-mode native`, `blocked` and `mapped`. Save and reopen the mapped case. [Read the three states](bench/returned.cjs). |
| `lightmap-2` | Repeat native and blocked with `--water-bend` and the same map. [Recheck all five](bench/bent.cjs), including the scene signatures, plate hashes and first three readings. |
| `account-1`, `account-2` | [Reopen the mapped scene](bench/account.py) with `--cpu --samples 80 --seed 1827`. Cases are `native blocked mapped sham` and `linear linearoff`. [Compute the separate means](bench/account.cjs). |
| `uniform-3,5,6,7,8,9,10,11,12` | [Make two cards](bench/uniform.py). Use `--cases linked water sealed inlet insea` and `--cpu`. The first five use 80 samples, seed 1827. The last four use 126 samples, seed 954. The flags below give the nine environments. [Measure](bench/uniform.cjs) and [audit the cards and patches](bench/audit-return.cjs) with `--tree`. |
| `filter-one`, `filter-cross`, `filter-rest` | Same cards with `--port --objects --both --cpu --seed 3187 --samples 64` and `--probe one`, `cross` or `rest`. [Check the path sums](bench/partition.cjs). |

| Flags on the two-card test | Cache numbers |
|---|---|
| `--port --objects` | 3, 11 |
| `--port --objects --both` | 5 |
| `--port` | 6, 10 |
| `--port --objects --flat` | 7, 12 |
| `--objects` | 8 |
| `--port --flat` | 9 |

The `--flat` switch disables the spatial light tree. Omitting `--port` gives the constant environment. The directional world on the card stand has bearing 0° so the two cards look along a common meridian. The complete harbour retains 21°.

### Further reading

- The Blender manuals on [light linking](https://docs.blender.org/manual/en/4.2/render/cycles/object_settings/light_linking.html), [ray types](https://docs.blender.org/manual/en/dev/render/cycles/render_settings/light_paths.html) and the [Light Path node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/light_path.html) explain the receiver list and the distinction between transparent and transmitted paths.
- [The light-linking API](https://docs.blender.org/api/main/bpy.types.ObjectLightLinking.html) and [membership controls](https://docs.blender.org/api/main/bpy.types.CollectionLightLinking.html) are the mechanisms used to create the exclusion.
- Pharr, Jakob and Humphreys, [A better path tracer](https://www.pbr-book.org/4ed/Light_Transport_I_Surface_Reflection/A_Better_Path_Tracer), explain how direct and continuation samples can represent the same light path. The Cycles measurements here stand on their own.
