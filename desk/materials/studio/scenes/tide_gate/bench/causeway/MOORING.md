# A wider berth for the first mark

The near float almost touches the top of the walk in the frozen `joint/model-12/night.png`. Across its 67 projected columns the minimum gap is two pixels with Arc and one with Shell. Cutting back the rear walk in a trial leaves seven. The chosen berth moves the entire first station 2.34 m along x and 4.70 m along the inlet, changing the direction to the near lamp by 0.49°.

## Install

Use [the two courses](README.md) with the default Arc or Shell. The berth is a separate choice. In the scene assembly, after the buoy inventory and final water geometry, before recording the manifest, call

```python
from . import mooring
result['mooring'] = mooring.build(s, result['port'])
```

Include `scenes/tide_gate/mooring.py` in the frozen code tree. Omit the call for a fresh control. On an existing scene pass `state='control'` to the same call to disable the modifier in the viewport and render. Reapply the default call to return to the outer berth. Use `mooring.pupils(s)` or the new `result['port']['buoyPupils']` for direct rays and `result['port']['buoys']` for the three horizontal positions. The inventory constant `port.BUOYS` keeps the stock positions. Any reflection or sampling script using the constant for the new mark needs to read the receipt instead.

## Selection

The first screen used 53 positions with no vertical correction at the frozen eye and wave phase. It counts rays reflected off the quiet wave mesh, through the front of the glass, continuing straight through the bounding ellipsoid of the mantle. A shift of 2.30 m along y at the same bearing clears 14 pixels with Arc and 13 with Shell but gives zero such rays within those gaps. At constant Δx 2.34 m the 4.60, 4.70 and 4.80 m trials give 44, 45 and 44 candidate rays inside the Arc gap. Moving farther along the same bearing costs apparent lamp area. The middle of those three trials places the mark at (9.74, 17.10) m.

At the chosen berth the height is fitted to the actual evaluated tide. At a 0.495 m waterplane radius we sample 96 azimuths at each position. The new offset of +9.633 mm preserves mean immersion to within 0.001 mm. The outline crosses the wave from −5.44 to +14.58 mm relative to the raised datum. That leaves over 31 mm below the sealing strip. Both levels are for the held phase. Rebuild when changing phase. There is no live wave follower.

On the wave-fitted geometry the projected float spans x 919–970, with its lowest pixel in row 372. The gap to Arc measures 27 pixels minimum and 28 median. Across all 52 columns the full harbour check finds only water at each of the 1,445 intervening pixel centres, up from 338 at the original position. The Shell alternative gives 25 and 26 respectively. All coordinates here use 1,024 × 576 with the origin at top left.

## Light through the chimneys

The direct check follows 4 × 4 subpixels through the two glass interfaces with Snell bending, Fresnel transmission and the real mantle triangles. The full harbour has no additional blocker on any of the 2,329 / 792 / 272 direct samples reaching the mantles. Both the middle and far lamp are unchanged.

| Lamp | Centre in px | Unit direction from the inlet eye | Apparent mantle in px² | Fresnel-weighted px² |
| --- | --- | --- | ---: | ---: |
| Near, original | 938.49, 325.61 | 0.423991, 0.905278, −0.026528 | 247.25 | 222.77 |
| Near, outer | 944.61, 319.06 | 0.429061, 0.903055, −0.019971 | 145.56 | 131.15 |
| Middle | 880.75, 310.70 | 0.375378, 0.926794, −0.011986 | 49.50 | 44.60 |
| Far | 850.35, 305.95 | 0.348374, 0.937328, −0.007233 | 17.00 | 15.32 |

All three retain the night emission setting 17 and colour (1, 0.416, 0.059). At equal exposure the nearest mantle has 41% less projected area after glass transmission, still 2.94 times the middle one. The mean transmission stays near 90.1%. These figures predict apparent area and relative signal under the same geometric optics. They omit air attenuation, roughness, water Fresnel weights, scatter, exposure mapping and postprocessing.

The Arc reflection check follows the first specular return, rejecting intervening solids or a second wave intersection, then refracts through the chimney. It finds 41 pixel centres reaching the luminous mantle across rows 387–389 and 397–399. The stock berth has none in this strip. Shell's less exact ellipsoid screen gives 28 candidates after the height adjustment. The reflected gold may form two broken flecks. Check these rows, the line of open water and the near-to-middle apparent size in a matched print. Both configurations of the buoy keep 67 and 179 of 497 flat-water solar samples at azimuths 21° and 22.5° respectively with an elevation of 8.2°. The centre lines to the gate and the two outer tower optics remain clear with Arc.

## Hardware, helpers and reproduction

The single `T0 · Outer berth` modifier selects the first station by physical distance from (7.4, 12.4, 0.72) m on `T0 · Mooring lights`. The control / field / control / field check moves exactly 10,412 vertices as a rigid unit to within 0.001 mm. The other 6,842 and 5,112 vertices are unchanged. Each station still has 128 mantle and 256 glass faces. No face bridges two stations. Both stock mesh references, the turning coordinate digest, face topology, material indices and smoothing flags stay intact.

The night host has four LIGHT objects and no VOLUME object. The test compares transforms, circuit and group, energy and render visibility on all lights, volume objects and meshes with a linked material volume output. The only such boundary within 1 m in plan of either berth is the open tide. The inspection lamp's brass sector and milk glass share the Buoys circuit and remain in their own positions.

Run the following from the nested studio directory using [the CPU setup](README.md#reproduce-the-geometry-checks). Use one command at a time with over 3.5 GiB of free virtual memory. The first script writes `gaps.json`. The second rebuilds the 305-object `joint/model-12` night host and writes `mooring.json` in the same scratch directory. The fitted module has SHA-256 prefix `885f7bbdf72a`. No render or GPU lease is needed.

```powershell
& $py -B -u -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import gaps; gaps.OUT=Path(sys.argv.pop(1)); gaps.main()' $lab $env:TEMP
& $py -B -u -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import gaps; gaps.OUT=Path(sys.argv.pop(1)); import buoycheck; buoycheck.main()' $lab $env:TEMP
```
