# Wetfoot, a rope seat for the landing

Optional detail for the foreground drum in [the inlet study](../../BRIEF.md). Reference views are [day](../../art/day.png) and [dawn](../../art/dawn.png). The comparison host is the archived `joint/eyepiece-1` build.

## Choice

1. A broad brass hoop would put a strong highlight below the hatch, leaving little warm oak in the cropped view.
2. A carved number would leave more of the wood visible. The turn of hemp would still need support.
3. **A short, rolled seat** carries the raised inner turn. Two slotted fasteners and a curved copper register make it read as a working fitting within arm’s reach. I chose this one. The small cast number “07” is fictional.

The 18 narrow facings follow the existing staves. Their irregular edges leave the original cabinet intact behind the joints. Grain bends across seasonal growth, and wetting darkens open pores and smooths the coat towards the heel. A few wet tracks reach higher. Crystals collect in sheltered joints, while drops sit on the outer face and cap. Tangled fibres on the three plies may pick up the sky. All surfaces are passive. The opening, rear sun slot, hoist and sliding shutter keep their original geometry and materials. The planks are separate.

## Assembly

Insert the following inside the chosen option in `expose.assemble` after the swinging reader and sockets, before focusing.

```python
from . import wetfoot
result['wetfoot'] = wetfoot.build(s)
assert signatures(s) == common
```

For the control, omit this call on a fresh build. To switch back in an existing scene, hide the collection returned as `collection` for render and viewport, and unhide the object returned as `original` in both. The replacement is a copy of the complete original line with only the inner turn moved and re-faced along the front. The operation expects the archived quay topology.

## CPU check

Run from the nested Studio root with the Studio Python and Blender paths on `PYTHONPATH`. Use a scratch volume with ample commit available. The checker loads the frozen code and its own `dawn.json` settings, pins the device to CPU and imports the current [wetfoot.py](../../wetfoot.py) only for the addition. It exercises the focus calculation but calls no renderer.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP = Join-Path ([IO.Path]::GetTempPath()) ('wetfoot-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $env:TEMP -ErrorAction Stop | Out-Null
$env:TMP = $env:TEMP
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
& $python -B -u scenes/tide_gate/bench/wetfoot/check.py --snapshot D:/Constellate-render-cache/TideGate/joint/eyepiece-1/code --report "$env:TEMP/notes.json"
```

The host has 303 objects and 1,109,309 base faces. The fitted version adds seven meshes, ten materials and 11,708 visible faces. The hidden original retains its 35,648 faces. The mesh checks count 6,664 moved vertices across 238 stations. Every brine drop (44) and salt crystal (120) touches wood. The lifted turn clears the seat, with the closest sampled rope vertex 0.448 mm away. The original, unchanged rear tail intersects the old oak in 45 polygon pairs. No extra intersections with the oak arise from moving the line. The shutter, cotton lint, dry volume, reader and mantle have no contact with the added detail.

| Bearing at 8.2° | Axis through cabinet | Axis through harbour | Disc through cabinet | Disc through harbour |
| --- | ---: | ---: | ---: | ---: |
| 21° | 24 | 24 | 5,049 | 5,049 |
| 22.5° | 31 | 31 | 6,096 | 4,311 |

The table holds before and after the fitting. All 234 lint centres are tested at each bearing on axis and with 197 directions across the 0.65° sun. No old or new rope or new detail enters any direct path before the original cabinet stop. Raising the slide 64 mm in a separate geometry check blocks every tested direction. Both cameras keep their previous visible centres, 222 at inlet and 233 at the hatch. The addition leaves all 4,941 samples across the service opening clear from each camera. The ten named target sightlines, lighting, camera and the original cabinet mesh fingerprints agree exactly.

At 1024 × 576 the inner turn under the hatch spanned rows 558.57–587.31. It now spans 541.43–569.25, leaving 6.75 px at the bottom. First intersections in the foreground include 12,443 samples of wet oak, 4,294 of the raised hemp, 520 of the register including 56 on the raised digits, and 54 of the salt. The two fastener areas have 182 and 154 samples, and the exposed roll below the line has 1,413. These measure available detail. Whether the highlights and the two digits read after antialiasing and lighting needs a photographic comparison.

Compare the same inlet crop at dawn and day, x 64–394 and y 410–576. Check the two fasteners near (150, 542) and (302, 531), the dark wet heel under the opening and the narrow roll beneath the hemp. Keep the lamp and cabinet exposure unchanged. Review the close hatch view for any distracting bright edge.


## Optional repair of the hidden free end

The old 45 polygon pairs come from three plies of the rear end entering solid oak around −119° local. No eyelet, ring or bolt sits there. The same end also cuts through both low turns between the back of the locker and the grass box. The original wetfoot option remains available on its own.

To use the repair, call it once immediately after `wetfoot.build(s)`.

```python
result['tail'] = wetfoot.seat_tail(s)
assert signatures(s) == common
```

The function hides the first replacement and keeps it intact. It copies the visible line, changes 980 vertices on just the first 35 stations of the rear end, then adds a closed six-turn binding of tarred twine over the compressed plies. The crossing passes over the crown. The wet oak, hatch, screw heads and lifted turn stay as before. To undo, hide the collection returned by `seat_tail` for render and viewport, and unhide its `original` for both. The original quay object should stay hidden until the whole fitting is removed.

I tried a bend over the two coils. Small arcs showed through the grass. The chosen end lies down on the deck beside the outer turn and rises gently into the old lay where it emerges. This is a geometric rest with a 0.41 mm minimum sampled gap to the boards. It adds 1,414 visible faces and uses the existing tarred coir finish. No extra light, shader or scene change is needed.

[The repair check](tail.py) uses the same environment and frozen plate as the earlier check.

```powershell
& $python -B -u scenes/tide_gate/bench/wetfoot/tail.py --snapshot D:/Constellate-render-cache/TideGate/joint/eyepiece-1/code --report "$env:TEMP/tail.json"
```

| Polygon pairs involving the rear end | Before | After |
| --- | ---: | ---: |
| Oak staves | 45 | 0 |
| Inner coil | 662 | 0 |
| Outer coil | 590 | 0 |

The changed piece and twine are free of all other surface crossings in the fitting. All four individual strands and the twine pass the self-intersection check. At both sun bearings the 234 lint paths, the finite disc counts above, shutter and service window all agree. Camera, light transforms, accepted line and original locker meshes are unchanged.

All six other saved views exclude the altered piece. The inlet check casts through the projected bounds of every changed face, including the binding. At widths of 1024, 2048 and 4096 px no first hit changed. At 8192 px two rays through a gap in the grass now meet another ply of the same line, 68.69 mm and 69.15 mm farther back at (545, 4206) and (545, 4207). The first object stays the rope. This can change the colour of those two samples. No other object is revealed or hidden. These are geometric comparisons at pixel centres. Indirect lighting and subpixel filtering still need a render.

### Retained contacts outside the repair

The visible free end already intersects the outer coil in 771 polygon pairs. Shifting that end would change the composition. Original deck contacts remain at the two low turns and the distant unchanged tail (10, 52 and 43 pairs). The spray garden meets the two low turns (20 and 178 pairs) and the quay’s rain beads meet the outer turn (34 pairs). The plies intentionally share a tarred core. These are display meshes, unsuitable as independent contact surfaces for a rope simulation.


## Optional lay of the visible free end

The old free end passed through the outer coil and rose as much as three centimetres above the deck. To dress just that end, add the following call immediately after `wetfoot.build(s)` or, for both repairs, after `wetfoot.seat_tail(s)`.

```python
result['end'] = wetfoot.lay_end(s)
assert signatures(s) == common
```

This last option places the terminal over the low outer turn. A seven-turn tarred whipping holds the compressed plies with a crossover and two paler markers. The rest falls in a shallow bend, resolves into three plies of wet hemp around the existing tarred core and comes to rest across the running boards. The lift keeps the cut end above the crop without adding a metal highlight near the small copper number. It reuses existing finishes and adds 1,992 visible faces. To revert, hide the collection returned by `lay_end` and restore both visibility switches on the object it names as `original`. Undo the options in reverse order.

[The CPU geometry check](end.py) uses the same environment as above. Pass `--leave-rear` to omit the earlier tail repair.

```powershell
& $python -B -u scenes/tide_gate/bench/wetfoot/end.py --snapshot D:/Constellate-render-cache/TideGate/joint/eyepiece-1/code --report "$env:TEMP/end.json"
```

The check compares 3,556 vertices on this end against the original. The other turns, rear geometry and material coordinates are untouched. All 771 polygon pairs through the outer turn are gone. The new free end and whipping have no intersections with other surfaces among the 12 nearby objects checked. The four strands and separate twine each pass the self-intersection check. As before, each rope has three plies sharing a tarred centre. The old contacts of the other turns with the planks, plants and beads are outside this option.

| Closest sampled vertex | Distance |
| --- | ---: |
| Whipping to supporting coil | 0.35 mm |
| Whipping to compressed end | 0.22 mm |
| Free end to boards | 0.18 mm |
| Free end to the nearest rain bead | 1.09 mm |
| Free end to the dowels and spikes | 3.01 mm |

At 1024 × 576 the changed footprint fits inside x 319–530 and y 540–575. The new end occupies 2,533 first-hit samples, including 116 dark and 41 light binding samples. It passes in front of 164 samples of the lower brass seat and 52 of the original cabinet trim. The 2048 × 1152 check confirms that the highest covered metal is at 0.861 m, below the access frame at 0.902 m. The number plate, both screw heads and the service opening remain in view. The six other saved views exclude the changed piece.

Both camera checks, all 234 fibre paths and all ten named targets agree before and after the repair. Each of the 21°, 22.5° and 25° bearings at 8.2° elevation was tested on axis and over 46,098 additional directions. The original 25° control still has 26 open cabinet rays on axis and 5,457 over the disc, with none clear of the full harbour. Closed shutter leaks are zero at all three bearings. At 17 points along the lower slit every point retains sun in the two harbour cases. The shutter blocks them all when closed. The 38° / 37° day axis is unchanged. The rope and binding do not enter any of 12,960 sampled paths from the three lower lamp opals towards the slit, lint, screws and tally.

These are CPU geometry checks in the complete `eyepiece-1` host with both tail options. The version omitting the rear repair was also checked in the isolated foreground. Judge the whipping’s legibility, wet highlights and slight loss of exposed brass on paired inlet renders with the same lighting.

