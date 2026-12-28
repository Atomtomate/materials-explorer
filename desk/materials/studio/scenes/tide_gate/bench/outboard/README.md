# Outboard trial

The recommended proof moves the launch 36 cm right and 1.45 m farther into
the inlet. The apparent width contracts by 7.9%. At 1024 the hull spans
x526–696. The dawn painting puts it at about x527–701. The fixed camera and
all other field geometry stay where they were.

```py
# In the field ferry branch, after launch, boarding, turnwake, tracery and foils
from . import outboard
result[tag]['outboard'] = outboard.build(s, result.get('water'), dx=.36, dy=1.45)
```

Omit this call or omit both distances for the original. To undo a live trial,
call `outboard.restore(s)` **before** removing any earlier fitting. A second
installation requires restoration first. Read the new `centre_m` and
`roots_m` from the outboard receipt. Earlier receipts preserve the original
assembly coordinates.

## Construction

World X and Y move as a unit. Hull Z, yaw, painted and emitting meshes, sockets,
circuits, energy, material references and T3 stay fixed. Each swept runner
meets the local height field independently. Refit the two original curling
lips by preserving each rib's signed height above its old analytic sea, with
each detached fleck following its own parent rib. Recompute the active wake
and spray from the original procedures, seeds, surface slots and new wave
samples. The previous data blocks are retained for restoration.

The selected crossing heights, aft near through forward far, are −0.55,
−13.42, +17.74 and −25.78 mm. A vertical ray through the actual T3 triangles
differs from those fitted heights by at most 0.195 mm. All 88 wake strips,
eight lips and four fans intersect the receiver. All four collar pairs meet
the struts, traces and fans. No contact with the enamel hull was found.
The active wake still uses 11,772 faces. The hidden original alternative is
available on reversal.

## Frozen model-12 inlet

Distances are centre-to-centre sample gaps in 1024-frame pixels. Overlaps
are square pixels at 2 × 2 samples per pixel. The spring column measures
projected overlap between the rigid craft and the visible spring. The wake
column measures its gap to the same spring. Pier overlaps are given in px².
The last two columns measure the
proportion of solar disk rays from sun-facing sail samples that miss the
gate and channel structures.

| Right, out (m) | Spring (px²) | Wake (px) | Pier | Near light (px) | 21° | 22.5° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, 0 | 144.25 | 5.00 | 5 px | 37.42 | 72.17% | 38.92% |
| .15, 0 | 61.00 | 5.70 | 2.55 px | 35.31 | 65.38% | 43.09% |
| .30, 0 | 9.00 | 7.16 | 26.50 px² overlap | 33.02 | 59.11% | 48.27% |
| .33, 0 | 5.50 | 7.50 | 36.75 px² overlap | 32.18 | 57.98% | 49.40% |
| .36, 0 | 4.00 | 7.50 | 48.50 px² overlap | 31.38 | 56.96% | 50.52% |
| .30, 1.10 | 6.75 | 3.04 | 3 px | 33.68 | 86.94% | 51.29% |
| .33, 1.30 | 6.25 | 2.92 | 3 px | 33.37 | 89.47% | 54.04% |
| **.36, 1.45** | **6.25** | **2.50** | **2.5 px** | **33.20** | **91.09%** | **56.14%** |
| .36, 1.60 | 6.25 | 2.50 | 3 px | 33.43 | 93.22% | 58.30% |

The lateral-only moves of 30–36 cm put the forward sail tip on a dark pier
edge visible through the mist at x643, y317–320. A smaller 15 cm shift is
the fallback if maintaining scale matters most. The deeper 36 cm trial
clears the planted spring terrace by only 0.71 px. Some distant cliff remains
behind the sail, about 626 px² versus 1086 originally. The shorter wake is
closer to the spring. Check both marks in the final print.

The sun is at 8.2° elevation. A 601-ray disk from the eye sees 601 clear
samples at 21° and 593 at 22.5° through the current gate. The eight blocked
rays hit that gate. The ferry adds zero obstruction on either path. This
also holds for the ideal flat-water mirror point and for the gate lamp and
near lighthouse sightlines. No physical intersection was found with the
piers, arch, lighthouses, buoys, tide staff, spring or terraced bank.

The 31-ray disk test uses a 32 mm grid across the sun-facing craft and a
0.65° sun. It estimates geometric access through those structures only.
It cannot predict material response, aerial extinction or actual brightness.
Straight perspective rays through the spring and launch use the first
intersection of the local sea mesh to discard submerged samples. The far
cliff and port silhouettes use mean sea level. The reported distances in
metres use extreme points of the craft and are sampled estimates.

## Cabin

Area-weighted cabin source yield survives every move unchanged. All lamps
together give 0 in day and switched-off night and 1.306681 area × linear Y
when lit. At the recommended berth 0 of 3,072 samples on the opal lenses
are directly visible from eye or dock through their own casting. 2,977
face an unobstructed route through the casting toward the eye reflected in
the flat sea. Reflectance in the field depends on the real waves.

For a new reading of the cabin pass, translate the original saloon witness
by (+9, −3) pixels, the chine by (+10, −5) and the water by (+9, −9).
These offsets follow the projected source centres and their ideal mirror
images. They are starting points for the new frame.

## Repeat

Use the Studio Python and Blender library paths, one CPU process at a
time, with scratch on D and adequate free commit. Pass the frozen model-12
directory containing `code` and `day-test.json` as the first argument.
The only new runtime module is `outboard.py`. The scripts use the existing
model-12 operators and coordinates with a bounded T3 patch on its original
grid. No render, simulation cache or GPU lease is needed.

* `check.py ROOT` checks source budget, contacts, casing, fixtures, and exact
  restoration over the lateral candidates. Add `--depth` for the outlying
  candidates or `--circuits` for day, dark and lit night.
* `sight.py ROOT` checks real port geometry, angular admission and the eye.
* `spacing.py ROOT` builds the frozen breakers, spring, bank and headland to
  measure first-hit spacing. Both geometry tests also accept `--depth`.
