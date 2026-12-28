# At the falls and under the ferry

[Daylight on the falls](index.html#detail=coast&zoom=fall) · [Dawn spray](index.html#detail=coast-dawn&zoom=runners) · [Moonlit wake](index.html#detail=coast-night&a=2&b=1&zoom=wake) · [Ledger](LEDGER.md)

**Keep the last curtain and the four short fans.** The bend at the lip still catches the sky. Halfway down, air shows through short gaps in the white ribbons. The burst at the foot is easiest to see by day. At night, the eye can pick out a small curl at each of the two nearer runners. The far bow contact hardly changes. It would be easy to lose it again in a coarser print.

The earlier white ribbons looked like continuous pieces of ice. Adding more bright surface at the top did little for the foot. The new water separates at several different points instead. The fine particles are most noticeable on the left. I would watch that area at a larger size before increasing their number.

## Where does the stream break up?

The inlet stays at 1,024 × 576, seed 1827, 40 samples, five volume bounces, native AgX print. Each hour has three exposures. The **earlier fitting** has the longer original turn and fewer details on the terraces. **Long ribbons** has the thinner wake, the terrace and a fresh set of seven lengths. **Breaking spray** changes the lengths and the splash where they land. It also adds a small sheet behind each runner. The last two share the same lamps, channel, material of the open water, exposure, wave phase and atmospheric bank.

| Hour | Longest run, earlier → long → breaking | Lip, long → breaking | Foot, long → breaking | Left bank, long → breaking |
|---|---:|---:|---:|---:|
| Day | 41 → 106 → 53 | .25353 → .25307 | .30433 → .41476 | .18558 → .22831 |
| Dawn | 38 → 105 → 47 | .18659 → .18704 | .19919 → .22196 | .11385 → .14201 |
| Night | 46 → 106 → 51 | .05800 → .05802 | .07593 → .09240 | .04390 → .06385 |

The [reader](bench/channel.cjs) takes linear Y from the original EXR. The last three columns use the lower median of three fixed rectangles, visible under **Lip and foot**. The longest run counts adjoining bright rows in a window 106 rows high. Three taps across each row have weights ¼, ½, ¼. A bright run can move left by one pixel or right by two on its way down. It can switch strands at a crossing.

A line counts as bright at 80% of the earlier fitting’s foam median for that hour. Lowering the threshold to 70% gives 106 → 63 by day, 106 → 48 at dawn and 106 → 58 by night. At 90% the three pairs are 106 → 39, 105 → 40 and 105 → 51. The visual decision survives either change. The original [geometry check](bench/breakers/README.md) used the ninth fitting as a reference. Here the reference is the tenth harbour with three options turned off. This matters when comparing medians.

## Can 75 pixels change the way a launch sits?

The four [fans](bench/foils/README.md) range from 12.5 to 17.8 cm high. They follow the leading water away from the backs of the runners. The spray is passive. Handing more light to the Cabin group would have changed the reflection under the hull as well.

| Measured print | Stern near | Stern far | Bow near | Bow far | Area weighted |
|---|---:|---:|---:|---:|---:|
| Day | 169.75 → 174.23 | 151.38 → 186.16 | 157.49 → 157.70 | 178.21 → 185.46 | 164.63 → 172.57 |
| Dawn | 137.46 → 164.48 | 92.66 → 138.96 | 141.65 → 171.48 | 126.43 → 148.37 | 130.30 → 160.05 |
| Night | 54.98 → 76.51 | 28.42 → 37.74 | 58.51 → 83.52 | 37.84 → 40.19 | 49.04 → 66.29 |

These values are weighted RGB display levels on a 0–255 scale. The [sixteen by sixteen ray mask](bench/splash.py) counts only new water visible in front of the wake or the sea. No sampled ray replaces the launch or its lamps. The four projected areas total 74.88 pixel equivalents, close to the independent eight by eight estimate of 74.95. The mask is fixed across all three exposures. A pixel near an edge contains a mixture of materials. This score measures how much the *area* changes. It cannot isolate the shade of a droplet inside it.

The [turn](bench/turnwake/README.md), [thin wake](bench/tracery/README.md), [torrent](bench/torrent/README.md) and [crest](bench/whitewater/README.md) have their own construction records. The spray uses gravity, artistic launch velocities and size-dependent linear drag. All of these exposures freeze a single instant. [Waterfall simulation with spray cloud](https://www.jstage.jst.go.jp/article/artsci/15/3/15_111/_article) treats the falling stream and suspended water separately. A natural next experiment would trace entrained bubbles into longer lived foam, as in [Guided bubbles and wet foam](https://alexey.stomakhin.com/research/siggraph2022_whitewater.pdf). Check whether the boat and the cascade still have distinct wakes after several seconds.

## Replay

The evidence root below is the joint cache. Use an empty target for new prints. `model-10/code` owns the earlier and long versions. `coast-11/code` owns the last one. The changed sky file adds an unused switch. Both sides leave it off. Exact source, geometry and lighting checks are in [channel.cjs](bench/channel.cjs). Retain the same seed across the comparison. A second seed is still desirable before interpreting individual levels at the smallest contacts.

```powershell
$base = '--fit wall ledge smalt octant kite cartridge --fittings pivots meridians valve staff buoys stand cleat reader --craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses boarding race ridge petals departure cleatlight'.Split(' ')
$controls = '--width 1024 --samples 40 --groups --bounces 5 --focus chord --spectrum quiet --sub 4 --linear-print'.Split(' ')
.\run.ps1 -m scenes.tide_gate.expose "$dst/model-10" dawn night day @controls @base --suffix coast
.\run.ps1 -m scenes.tide_gate.expose "$dst/model-10" dawn night day @controls @base tracery torrent loggia
.\run.ps1 -m scenes.tide_gate.expose "$dst/coast-11" dawn night day @controls @base tracery torrent loggia breakers foils
.\run.ps1 -m scenes.tide_gate.bench.splash "$dst/coast-11/fans-16.json" --sub 16
node scenes/tide_gate/bench/channel.cjs "$dst"
```

The plate reader checks the five changed source records of this archived pair. If repeating both sides from one shared source tree, preserve the two original manifests to distinguish the archived comparison from a new variant.
