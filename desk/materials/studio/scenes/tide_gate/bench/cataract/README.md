# Water through the turn

Compare [the candidate](../../cataract.py) with model 13 under the same sky. The [dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) studies show a luminous upper arc around darker blue openings, with returning spray reaching out over the sea. In model 13 the strongest marks follow individual ropes of water almost straight down. The foot ends more abruptly at the right.

## Installation

Keep the same water receipt. In the existing breakers branch, add these lines immediately after `breakers.build`.

```python
from . import cataract
result[tag]['cataract'] = cataract.build(s, result.get('water'))
```

Omit both lines to recover the reference. For a live reversal hide the returned collection and restore viewport and render visibility on each object in `replaced`. The originals remain intact. The pass stores seven mesh copies with 45,264 base faces in total and one copied material. It adds zero visible faces, lights, volumes or emitters.

## Flow and light

- One shallow transverse wave travels across the old ballistic sheet, rims and streams. Time of release is approximated by the square root of the fraction fallen. The wave acts along the throw axis and fades out at both ends. Its largest displacement is 29.3 mm. A wider sideways curl covered 25 barrel samples and was discarded.
- A broken skin with submerged bubbles crosses the bend obliquely. The two sides of the sheet give the local chord length. For spheres of radius `r` with volume fraction `f`, the section per unit volume is `3f/(4r)`. Half the chord at each face gives interception `1 − exp(−3fd/(8r))`. The existing wet bubble shader takes that share of the remaining path. Radius 0.23 mm and volume fraction 0.015–0.84% are visual assumptions.
- Where the skin opens, the residual path mixes toward attenuation through the half chord from [pure water coefficients](../../water/optics.py). Closed pockets keep the [original core](../../spring.py). The wider streams vent air on the same release field. This approximates a distribution of local paths with vertex attributes. It does not resolve multi-bubble transport or oblique chord length.
- The [rebound](../breakers/README.md) expands toward the open side above the fixed landing. Fine parcels dilute in inverse proportion to the increased cross-section. The froth thins as it fans out. Maximum parcel displacement is 0.516 m. The existing sea and waterline foam are untouched. This is a posed flow and the porous parcels can overlap.

## Evidence

[check.py](check.py) reconstructs the complete 316-object dawn receipt with its original archived modules on CPU, then switches the water locally. On that host the four falling meshes retain 99.76–100.02% of the previous enclosed volume. The seven replacement meshes are closed, oriented and have positive volume. The main sheet, crossing streams and torn lengths have no nonadjacent self-crossings. All seven lengths meet the sheet, froth and landing. All four impact clusters touch both the sheet and waterline foam.

- All 2,491 protected vertices at the foot and mouth match. The exact sets of intersecting face pairs against the barrel (942) and headlands (158) match. None touch the stone arch, abutment or thrift.
- Ten channel readings match. The smallest clearance to a lamp cone is 20.293°. At 21° and 22.5° with 8.2° elevation the cabinet keeps 24/24 and 31/31 open axial routes. The enclosing sphere for both versions clears the entire 0.65° source from all 234 fibre centres by at least 12.95°.
- At inlet pixel centres against the local waterfall, outlet and cliffs, all 4,182 visible barrel samples survive. Geometric coverage in the middle stays close at 82.03% → 82.14%. Mean first-hit air weights in the turn rise from 39.8% to 42.8%. Air weights above 74% fall from 23.45% to 17.39% of those hits.
- The spray coverage test multiplies direct remainders across porous faces before the first resolved surface. Centre interception drops from 36.40% to 34.05%, while the outside flare rises from 1.32% to 17.91%. Affected primary paths increase from 3,366 to 3,766. Both versions reach eight transparent faces at the 95th percentile and 16 at maximum. This omits secondary rays and transparent objects elsewhere.

[swatch.py](swatch.py) uses a single CPU thread and the same dawn vault for two 134 × 172 material crops. It retains local rocks, barrel, receptor and falling water, with 10 samples per pixel and no air layer or denoising. The first attempt opened the entire turn toward pure-water transmission. Its dark tenth rose from 76 to 115 display levels and the bend flattened. The final choice couples that change to the broken skin only.

| Region | Mean display level, old → new | P90 minus P10, old → new | Model 13 mean linear Y at dawn / day / night |
| --- | ---: | ---: | ---: |
| Turn | 120 → 132 | 89 → 58 | .238 / .412 / .096 |
| Flight | 110 → 113 | 80 → 74 | .211 / .282 / .076 |
| Tail | 112 → 113 | 87 → 80 | .223 / .334 / .078 |
| Impact centre | 123 → 125 | 57 → 53 | .223 / .428 / .088 |
| Outer flare | 72 → 89 | 100 → 114 | .119 / .195 / .052 |

[meter.cjs](meter.cjs) uses nonoverlapping 3 × 3 pixel cells and reports mean, P10, P90 and their difference. The first two columns are weighted RGB display codes from the noisy local swatch. The final column is scene-linear luminance from the full denoised reference EXRs. Compare like exposures within each series. The print remains decisive. Look for an open dark channel under the left third of the arch, the thin gold edge above it, and a visible outward kick below. I would keep model 13 if denoising turns the upper arc into an opaque white cap.

## Reproduction

Run from Studio with Blender on the Python path, sufficient memory and a scratch folder on D. The geometry check never renders. The optional swatch requires an unused destination.

```powershell
$base = 'D:/Constellate-render-cache/TideGate/joint/model-13'
$test = 'scenes/tide_gate/bench/cataract'
$out = 'D:/Constellate-render-cache/TideGate/cataract'
python -B -u "$test/check.py" --snapshot "$base/code" --report "$out/audit.json"
python -B -u "$test/swatch.py" --snapshot "$base/code" --dest "$out/pair"
node "$test/meter.cjs" "$out/pair/control.png" "$out/pair/trial.png"
node "$test/meter.cjs" "$base/dawn" "PATH/TO/TRIAL/dawn"
```

