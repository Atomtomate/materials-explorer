# Star glass integration note

## Registered camera at 18×

**Keep flinque for the registered room.** The precision example helps at a raking angle. At first light in the 18× room camera the change is very small. With the same seed, 64 samples, lamp off, exposure, lighting and CUDA device, the mean absolute luma change is 0.242 on 0–255. Just 0.081% of pixels differ by more than ten levels. At 390 px this falls to 0.033%. The gap from the 40 to the field changes from 108.1 to 106.8 at phone width. The press fit and sweep keep the same bounds.

[First light · held](plates/enamel-dial.webp) · [First light · precision](qa/plates/precision-dial.webp) · [Held at 390 px](plates/enamel-phone.webp) · [Precision at 390 px](qa/plates/precision-phone.webp) · [Low angle · held](qa/plates/strip-glance.webp) · [Low angle · precision](qa/plates/precision-glance.webp)

For an inspection or a later room comparison the separate entry point is `scenes.studies.star_glass.examples.vitreous.qa.precision.build(m, settings=None)`. It retains the full rounded lip, silver, warm ivory and controls. It recuts the seats on the true arc at intervals of at most 0.115 mm. The Bump distance on the external glass changes from 0.029 mm to 0.0075 mm. This adds 301,634 evaluated equator triangles. The study builder continues to select `flinque`. All images here retain the original lamp, book and press in the room.

## Midnight follow-up

**The extra polish and recut have little visible effect at either hour in the 18× camera.** At 00:00 with the original lamp on, the mean absolute change is 0.087 display levels. Only 0.0222% of the 18× image changes by more than ten levels, falling to 0.0090% at 390 px. The gap between the 40 and the open field at phone width changes from 68.8 to 68.3. The lower blue reflection and the 40 remain visible at midnight. The machined pattern is subtler. Keep the held `flinque` input for this camera. The separate `qa.precision` option is useful for oblique views and inspecting the contact between the inlays and the blue.

[Matched first light](qa/index.html#dawn) · [Matched midnight](qa/index.html#midnight) · [Both hours at phone size](qa/index.html#hours) · [Midnight held](qa/midnight/flinque-dial.webp) · [Midnight recut](qa/midnight/precision-dial.webp) · [Held at 390 px](qa/midnight/flinque-phone.webp) · [Recut at 390 px](qa/midnight/precision-phone.webp) · [Method and readings](qa/README.md#first-light-and-midnight)

## Precision proofs and the numeral contact

**The held flinque assembly is unchanged.** The [joint viewer](qa/joint/index.html) is a separate inspection of the recut 40. An empty pocket and a deliberately raised copy distinguish an exposed sidewall from the [reflection of the underside](qa/joint/index.html#paths). The paired wall triangles and the optical treatment under the ivory are confined to disposable inspection copies. They do not change either the room builder or the recut control.

The [agent guide](../../AGENT-GUIDE.md#verify-saved-images-without-overwriting-them) separates read-only verification from scratch renders and evidence replacement. Both original image checks passed with UTF-8 output. The 52 original WebPs had identical SHA-256 values before and after each check. This follow-up did not edit the existing settings export, return-link test, renderer or combined edition.

## Frozen input

**READY TO HOLD · 27 December 2026, 22:09 UTC.** I recommend the exact **flinque** option for the shared room. There are **no geometry, finish, lighting or setting differences** between the isolated builder and the flinque images. No source switch is scheduled. Further experimental lettering and edge shapes are separate from this build. The original upper instrument builder, press, tape and edition have not changed. the project owner asked to try the physical layer and has not expressed a further choice of a particular variant.

```python
from scenes.studies.star_glass.examples.vitreous import study
assert study.SELECTED == "flinque"
root = study.build(m)
```

Continue to call this only inside the existing upper instrument collection. The defaults are `readingDeg=34.6`, `scale="ink"` and `cut="table"`. The existing brass alternative deliberately has no transparent blue layer.

[Open comparison](index.html) · [Earlier 18×](plates/coat-dial.webp) · [Flinque 18×](plates/enamel-dial.webp) · [Earlier phone](plates/coat-phone.webp) · [Flinque phone](plates/enamel-phone.webp) · [5×](plates/enamel-joint.webp) · [Whole](plates/whole.webp) · [Room](plates/room.webp) · [Glare](plates/rake.webp) · [Cut](plates/section.webp)

The paired dial views use 06:15 lamp off, seed 23, 64 samples, the same native Cycles CUDA device, room, projection and exposure. Both smaller plates use identical Lanczos resampling. The [first dial](../../../../inventory/proofs/glass-scale-early.webp) is historical. The two measured controls were rendered afresh. The original room props in these comparisons differ from the other new studies in the shared room. The stored [frame record](evidence.json) and [operating notes](README.md) include the tests.

The [20 µm cuts with lighter glass](plates/argent-azure.webp) retain glints around 40. The [moving scale](plates/rule-reading-silver.webp) uses satin silver, two turned screw seats and a brass slide. Glare increases around 70°. At 390 px the measured separation between the 40 and the open field falls from 125.8 to 108.1 display levels. The handwheel and both stars are unchanged.

The optional assembly has 574 pieces in the ink setting. It adds `equator.silver` and keeps the same controls. There are 2,000,006 evaluated triangles across the fixed equator, up from 578,222. The glass depth over silver measured 0.426–0.691 mm across 20,844 paths. The silver enters the hidden back of the glass by 3 µm so rays encounter solid metal without an air interface. The turn under the graduations is 0.145 mm deep. There are 36 mortised gold markers. The index clears the zero by 0.250 mm. There are 4,608 common perimeter vertices. In the actual press, the swept volume clears fixed geometry by at least 0.29861 mm, with 1.81076 mm at the closer end stop over 0–50°.

The packed file at `.work/study-star_glass/vitreous/live/Star-glass-flinque.blend` has four linked scenes and five packed images. The 896 × 640 patch rendered after reopening in a new process differed from the fresh builder by 0.000056 of an 8-bit step on average, with a maximum of one step.

## Additional evidence with the same room input

The [moving gauge](index.html#trace) samples 783 stations on the untouched glass and silver in the four-view file. At 42.55° the 0.43–0.69 mm field thins to 0.254 mm at the two points sampled 5 µm from the ends. The [bench comparisons](qa/index.html) retain extra polishing and inlay tests for close inspection. Their alterations are local to those comparison scenes. The optional [precision example](qa/index.html#together) combines the recut lettering and the lower ripple for oblique detail views. At 18× with the room camera its mean change from the held reference is 0.242 display levels. The study continues to select `flinque` with no change to rendering inputs.

