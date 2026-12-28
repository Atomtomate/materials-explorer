# Fresh water behind the foils

Use the passive finish as a paired trial at the accepted model-13 crossing.
Add `'alongwake'` to `fitting.CRAFT`, with `('alongwake','outboard')` in
the dependency pairs in `expose`. Immediately after the four-contact check
in the field ferry branch, install the finish.

```py
if 'alongwake' in craft:
    from . import alongwake
    result[tag]['alongwake'] = alongwake.build(s, result[tag]['outboard'])
```

Omit the switch for the original. To remove an active fit, call
`alongwake.restore(s)` **before** `outboard.restore(s)`.

## Diagnosis

At 1024 × 576 the four upward fans, including their drops, cover 61.5 visible
square pixels. The adjacent lips and tracery hide much of the remaining
footprint. The sea and hull do not hide the visible tips. Direct illumination
is a separate issue. The dawn sun is on the back of 94% of the reachable fan
facets and 96% of the reachable close trace samples. At night, clear paths
to the moon cover 93% and 85% of the two near contact regions, but only 0%
and 7% of the two far ones. Hull shadow is important. These figures come from
the first visible geometric normal and a ray toward the centre of the source.
They exclude multiple scattering, translucent shadow paths and extinction.

In the frozen night passes, Natural provides 0.10039 of 0.11061 mean linear Y
on the close marks and Cabin 0.00878. The near and far contacts differ by a
factor of roughly four. Lifting a lamp would affect the channel and saloon.

## Material change

Four local finishes use the same water IOR of 1.333. The airier hearts of
the two higher jets return more diffuse light. The short fans and troughs
retain rough transmission. Low, narrow outflows keep a more translucent
bubble layer. Each small bead uses one material around its full circumference.
The 145 mm split between jets is an artistic proxy for the existing flow
speeds and heights. It falls between the measured 126–128 and 159–174 mm
fans in this pose. No view, mood, lamp or screen coordinate enters the fit.

Only material slots and face assignments change. The original slot indices
are saved on each object. At model-13, 416 fan, 915 lip and 2,886 turn faces
receive a new finish. The trace selection is within 1.12 m of a runner and
315 mm of its outflow axis. Dark gaps, the existing clear spray and the
long double trace remain. The test verifies mesh identity, coordinates,
face loops, smooth flags, normals, light groups, 4 + 8 + 88 wet panels and
exact restoration.

## Small CPU comparison

The test uses the frozen pose, camera, sky, light directions, gate, crossing
materials and true local T3 grid. A 166 × 28 sample includes the four
contacts at display scale. It omits the surrounding city, spring, air banks,
foreground devices and much of the distant sea. It uses fewer bounces than
the complete field. These are raw estimates with one seed, 16 samples for
dawn and day, 32 for night. Only compare within each pair.

| Mood | Original Y | Fitted Y | Mean gain | Fans | Lips | Short trace | Outer sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dawn | .41052 | .44924 | 9.4% | 16.5% | 17.2% | 5.9% | −0.1% |
| Day | .59001 | .65801 | 11.5% | 6.1% | 12.4% | 11.7% | −0.05% |
| Night | .11218 | .13114 | 16.9% | 11.3% | 18.3% | 18.1% | −0.2% |

The initial uniform dense core reduced the far bow trace by 34% at dawn.
The lower-jet treatment turned this into a 15% gain. At night, the near
bow and aft contact regions rise 24% and 15%. Red on the lips increases
29%, blue along the short trace 19%. The isolated far bow fan still falls
13% over its tiny 8.8 px² footprint at night. The nearby bubbles and lips
bring that whole contact up 7%. The far bow median is nearly unchanged.
Judge that shadow and the surviving gaps after the whole-field print filter.
None of these tests establishes a full-frame gain.

## Repeating the checks

Use the Studio Python and Blender library paths, with scratch on D. Run one
CPU process at a time. Let `ROOT` be the frozen `joint/model-13` directory and
`SCRATCH` be the existing `D:/Constellate-render-cache/TideGate/alongwake`
folder. Run the scripts from Studio with `python -B -u` and their full path
under `scenes/tide_gate/bench/alongwake/`.

* `check.py ROOT` checks installation and reversal.
* `visibility.py ROOT SCRATCH` samples the geometry on a 4 × 4 subpixel
  grid and writes the measurement mask. This mask is for the bench only.
* `field.py ROOT SCRATCH night dawn day` reads the frozen raw passes.
* `paired.py SCRATCH BASE.exr NEW.exr` compares matching 1024 × 576 inlet
  EXRs or the two local CPU samples. It needs only standard Python. Use the
  same placement, source group, camera, samples and exposure in both files.
* `sliver.py ROOT SCRATCH night original 32` and
  `sliver.py ROOT SCRATCH night second 32` repeat the small material pair.
  Use 16 samples for dawn and day. The code accepts the variant name as the
  file suffix. Every fit uses the current module.

The close mask covers 724.1 square pixels within 1.05 m of a contact.
Subpixel weights include background and other layers in partially covered
pixels. The outer sample is the next 100 square pixels of visible wake in
the same patch. Use the full image for the longer negative gaps.
