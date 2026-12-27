# Star glass integration note

**READY TO HOLD · 27 December 2026, 22:09 UTC.** I recommend the exact **flinque** option for the shared room. There are **no geometry, finish, lighting or setting differences** between the isolated builder and the flinque images. No source switch is scheduled. Further experimental lettering and edge shapes are separate from this build. The original upper instrument builder, press, tape and edition have not changed. Gabri asked to try the physical layer and has not expressed a further choice of a particular variant.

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

