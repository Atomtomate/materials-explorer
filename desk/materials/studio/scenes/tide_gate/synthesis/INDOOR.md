# What the desk studies tell us about the harbour

[Main conclusions](README.md) · [First indoor tests](INVESTIGATION.md#can-a-darker-mark-stand-out-more-clearly) · [Object studies](../../studies/README.md) · [Repeat these checks](AGENT-GUIDE.md#indoor-comparisons)

These experiments have their own cameras and light sources. Their numerical results stay with the desk fixtures. Three methods carry over to the harbour.

## A point and the gap beside it

| [Earlier bead](../../studies/star_glass/examples/orrery/plates/held-0615-off-fan.webp) | [Bead with a shaped return](../../studies/star_glass/examples/orrery/plates/almanac-0615-off-fan.webp) |
| --- | --- |
| ![An almost round white glow fills the brass ring](../../studies/star_glass/examples/orrery/plates/held-0615-off-fan.webp) | ![Dark gaps make a fan of blue and white spokes visible inside the ring](../../studies/star_glass/examples/orrery/plates/almanac-0615-off-fan.webp) |

At [18× inside the armillary](../../studies/star_glass/examples/orrery/index.html#fan) select **Panel** and **Gap**. Each patch is five pixels square. In the [recorded dawn prints](../../studies/star_glass/examples/orrery/diagnostics.js), median luma at the panel reflection barely changes, 218.75 to 218.56. The dark gap falls from 220.82 to 21.49. Much of the relief comes from interrupting a broad reflection. I [rechecked the archived WebPs](indoor.json). All eight patch medians, including **Core** and **Both**, agree with the recorded values to within one level.

The [sections through the fitted bead](../../studies/star_glass/examples/orrery/INVESTIGATION.md#what-does-one-ray-see-inside-the-bead) explain why two nearby pixels differ. At (623, 524) the ray misses the luminous centre by more than 2 mm and can see the panel. In the gap at (610, 398) it would see the panel, but meets a guard 0.350 mm after leaving the bead. The two images change the complete assembly. A ray path explains access at a pixel. It cannot alone partition that pixel’s energy between the panel and the emitter.

**Carry over to the signal.** For the [kite](HARBOUR.md#did-the-larger-kite-improve-the-edge), keep the tip and its neighbour under observation separately. To check for real light on a receiver, use the on/off pair on ivory.

### Does moving the point solve both overlaps?

The [−15° end fitting](../../studies/star_glass/examples/orrery/terminal/README.md) pulls the last blue point away from a reflected panel and closer to its preceding neighbour. I [remeasured eight native pictures](bead.py) at eight reduced widths. The two gaps answer different questions. For the panel use the trough between the point and the reflection. For the preceding point use the median of the middle third of the link. Subtract each from its dimmer endpoint.

| First light, revised fitting | Gap to panel | Gap to preceding point |
| --- | ---: | ---: |
| Desk at 390 px | 126.09 | 101.76 |
| Room at 390 px | 23.02 | 14.57 |
| Room at 375 px | 30.70 | 0.22 |
| Room at 240 px | 1.78 | −23.39 |

At 375 pixels across the room, the panel gap grows while the other one practically closes. At 240 pixels the middle of the link is brighter than the dimmer endpoint at [both times](bead.json). Check each neighbour at the actual width. A detail view can support a different choice from the full frame. Apply the same two-sided check to the star and the nearest scale ticks.

## Can a change in the file look like a change in the glass?

Compare the lower edge of the opal against the pale interior of the [reading lamp](../../studies/reading_lamp/examples/reflector/index.html#test=opal&time=dawn&view=part&cut=50). The [glass trial](../../studies/reading_lamp/examples/reflector/INVESTIGATION.md#which-part-of-the-opal-should-carry-the-frost) adjusts both the outer matte share and the inner mixture. The final comparison changes the metal wipe while retaining the opal. The [meter](../../studies/reading_lamp/examples/reflector/limb.cjs) samples 25 columns across the projected edge and takes the median absolute difference in display codes.

| Dawn at 894 pixels | [Earlier cover](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-broadgold.webp) | [Revised cover](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-pearl.webp) | [Same cover, new wipe](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-pearlwipe.webp) |
| --- | ---: | ---: | ---: |
| From the exposure PNG | 7.01 | 19.55 | 19.55 |
| From the published WebP | 5.80 | 17.70 | 19.33 |

**The glass effect survives.** At all three widths, 1,608, 894 and 390 pixels, both formats show much stronger separation with the revised cover. The apparent 1.62-level gain from the new wipe at 894 pixels occurs only in the WebP comparison. In the PNG the edge reading agrees to three decimals at all three widths. Use the same input stage on both sides. A difference of one or two display levels needs a check before the delivery conversion.

**Carry over to the gate.** The [far marker at dawn](HARBOUR.md#which-bank-makes-the-far-marker-easier-to-read) also changes rank between two stages. There the comparison is raw light against the processed print. The lamp example isolates a later difference between two image files.

### Did tilting the lamp strengthen the light or move it?

With the [reading lamp](../../studies/reading_lamp/examples/reflector/index.html#beam) aimed at −12°, 0° and +12°, the powered-to-dark ratios at the centre of aim are 2.09, 3.32 and 4.55. Those readings follow the light onto different parts of the page.

I held the three [29 × 29 squares](../../studies/reading_lamp/examples/reflector/paper.cjs) fixed and subtracted the dark exposure at each pose. On the centre square, the pre-glare gains are **0.20879, 0.22325 and 0.20865** in linear Y. The largest gain is at the neutral pose. From one extreme to the other, the left square loses 23% of its gain while the right gains 44%. The same ranking holds before denoising. The [fixed readings](../../studies/reading_lamp/examples/reflector/evidence/measurements.json) support movement across the page, with the same power setting throughout. Use fixed stripe positions as well as a moving beam centre on the ferry.

## A sheet can fill its own shadow

In the [atlas trial](../../studies/atlas/INVESTIGATION.md#what-did-the-paper-treatment-change), enabling thin-wall scattering brightens a lifted sheet’s shadow by 1.68 codes and darkens a nearby lit margin by 2.92. The separation falls by 4.60. A distant control changes by just 0.025. The [independent readings](room.json) distinguish the scattering switch from a replacement of the whole stock, which also changes texture and relief.

**Carry over to the cloud.** Check both sides of the [shadow boundary](HARBOUR.md#can-the-cloud-deepen-its-own-shadow-without-becoming-more-opaque). Record what the light reaches, what the observer sees and what other surfaces changed. Paper and cloud need different transport models. The common test is a matched lit area, a shadow and an independent control.
