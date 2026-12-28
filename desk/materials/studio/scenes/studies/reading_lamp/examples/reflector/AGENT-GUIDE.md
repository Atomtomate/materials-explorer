# Reading a spun reflector

When metal looks like a stretched image, follow a real reflection before changing the noise texture. Start with the [matched room comparison](index.html). The [investigation](INVESTIGATION.md) separates the visual observations from the proposed causes.

## Reuse the selected assembly

Use [the independent builder and its four settings](REVIEW.md#controls). Load the lamp before lighting, keep the same two emission materials and aim the panel with the arm after a pose change. Use [the complete head](index.html#test=result&time=dawn&view=part&cut=50) to judge the result. Inspect the [last finishing change alone](index.html#test=turning&time=night&view=part&cut=50) before increasing the grain strength. The broad window should stay legible through the crossed polish. Use the [2× desk](index.html#test=result&time=dawn&view=whole&cut=50) and [18× metal](index.html#test=result&time=night&view=flare&cut=50). Choose Full frame and alternate the two sides at 100%, 390 px and 240 px. On the desk the 24-fold component falls from about 10 to about 3 at phone size. A new periodic defect in a different lamp may occur at a different frequency.

## Start with the shape

1. Keep the eye, full sensor, view transform, lights, sample budget, denoiser and seed fixed. Inspect a whole lamp, the 6× head and a native 18× crop. The right edge of the large window and the bend above the enamel are sensitive landmarks. Test [dawn](index.html#test=result&time=dawn&view=reading&cut=88) and [night](index.html#test=result&time=night&view=reading&cut=88) separately. At room width start the comparison at 88% to place the divider on this lamp.
2. Hold geometry and material fixed. Increase total / diffuse / glossy / transmission bounce limits once, here 6 / 2 / 3 / 5 to 16 / 8 / 8 / 12. Measure the same outer arcs. Check the lit bowl separately.
3. Keep the forming operation fixed, including the heights and derivatives of every flute. Triple subdivisions around and along the shoulder. Compare the projected chord miss in pixels and the bright streaks in the actual render. A small miss does not rule out an oscillating normal.
4. Trace smooth normals along the front 120° at several heights. At 19 mm, sixteen reversals despite denser mesh make the pressed ribs the next variable to test. Near a pole, azimuth can reverse even on a smooth dome. Inspect the direction in 3D before diagnosing a fold there.
5. Keep the exact contact circles. Start with a continuous meridian and no regular relief. For this 40–49 mm local radius, try 0.02–0.06 mm of slow runout. Compare with the 0.36 mm, 24-lobed original. If the surface needs a stiffening bead, roll it around the circumference and check the reverse face too.

## Give the tool a real distance

Use object-local millimetres. Make one point attribute equal to accumulated arc length along a meridian. A circular pass can use `(s, x/k, y/k)` for finite tangential correlation. Start around `k = 5–12`, then inspect the local scale transform. A single projected direction can collapse as the surface turns. Check both the 50th and 95th percentiles.

The trials bracketed the across-grain pitches at 0.10–0.13 mm for fine polishing and 0.48–1.16 mm for broader passes. A 6× view cannot resolve every cut. It should still show the window bending over the sheet. Use an actual tangent around local Z for the metal, and a distinct softer surface normal for the coating. Test a buffed and a satin finish without changing the die. Too much anisotropy can stretch one reflection even when no image texture exists.

## Protect the fit and the light

The rolled mouth, blue carrier, optical axis, socket thread and existing adjustment stops are constraints. The room writes to `m['bulb']` and `m['lining']`. Never edit their shared properties. Evaluate the original gains, then check the panel against the inside of the new shade and its distance to the glass. The first optical test left ≥3.25 mm aperture reserve and 2.32 mm to the glass, using the existing desk panel. On the final bell the corresponding reserve is at least 3.92 mm. In [the inspection from below](index.html#test=result&time=dawn&view=under&cut=50) the dark recess follows a real gap of about 2.30 mm. Check the two metal rolls in section before lightening an edge in the shader.

A controlled clipping test is useful but insufficient. Inspect the keeper in profile, the brightness change across and down the globe, and any unbroken strip of light along the lining. At midnight compare the same atlas with the reading lamp off and on. A bright-looking bulb need not illuminate the page.

## Separate fresh work from saved evidence

The [commands](README.md) distinguish reading archived WebPs, rebuilding geometry in memory and rendering a fresh tagged exposure in scratch. The measured PNGs and any scene-linear passes are separate from the compact WebPs. A difference smaller than one display level can be obscured by WebP compression.

## When the bright stripe bends like a hook

Measure the tangent at the top of the rail and at the first gauge above it. At a 20.56° rail, holding the first ring at the original 48.76 mm radius forced a 44.47° return. Raising the radius to 49.761 mm freed that tangent. Hold the mounting lands, measure the change in overall shape, and start again from the end constraints. [The convex trial](INVESTIGATION.md#why-release-the-shoulder-at-the-enamel-rail) fits the upper socket by integrating the tangent and solving for its angular progression.

- Keep separate allowances for the wall, the bead and any machining afterwards. Here a nominal 0.8 mm wall and a 0.048 mm low bead give a measured minimum 0.799 mm across that section. Check the first and last short chords as well as the wide body.
- Trace a real panel through the evaluated camera, the smooth normals and the first visible surface. For each ring plot the midpoint of the paths that hit this panel. Follow that line from the mouth towards the socket. Moving its sharpest bend closer to the enamel can hide a kink. Measure how far it runs back past the lower end. Verify in the real image with roughness, glow and denoising on.
- Save the raw, filtered and glow passes at least once. The [filtering test](INVESTIGATION.md#does-the-denoiser-create-the-streaks) shows why noise energy alone cannot establish that the real texture survived. Test with a return of the original warm lacquer on a fixed mesh before changing the colour of the light.

## When the brush looks dragged across the metal

1. Inspect at room width, 2× and 6× before zooming. A row of broad repeated windows calls for a shape test. A long mark that stays after the profile is corrected calls for a coordinate check. Compare the same cut at two hours.
2. Keep the circular groove tangent and the sparse handling marks separate. The [single wipe test](INVESTIGATION.md#does-the-longer-score-belong-to-the-spinning-tool) shortens a 0.14 mm wide contact from an axial reach of 6.4 mm to roughly 1.17 mm along the sheet. Use an integer number of turns for a closed angular warp. Test 3–5 widths of reach for broad 1–1.5 mm passes and 8–12 for a fine scuff. Include an unaltered sample.
3. At 18× compare the same pixel field before denoising, after denoising and after glare. A broad band already in the first image is real in the transport. If only tiny cuts disappear, increase sampling in a matched test before adding stronger texture. Keep the native files for measurements. In this example “Follow one reflection through the denoiser” contains 56-sample crops of the shoulder at both hours. Compression and resizing can both conceal a fine score.
4. [Measure the visible lay](lay.py) only between trials sharing the same blank. A smaller coordinate ratio does not guarantee shorter visible marks under a large light. Check the right-hand window and the small warm return on the left. An isotropic speckle is a failure even if it breaks every long line. For a suspicious fleck, [compare its exact location](INVESTIGATION.md#what-survives-a-close-inspection-of-the-brass) across exposures. Check a displaced control and the noisy pass before calling a mark a surface flaw. Use another seed to investigate a suspected sampling artefact.

## When the cover loses its lower edge

Give a guarded disk a separate wall of opal. Check support at the upper bearing and reserve under the bulging glass. On this 24.8 mm cover the [direct-light estimate](parts/aperture.py) compares a flush disk with guard depths of 2.4 and 3.81 mm for an 8.14 mm source radius. The 3.81 mm guard improved the lit gradient in the rendered room. Test the polished face and protected white layer independently. The [polished example](INVESTIGATION.md#which-part-of-the-opal-should-carry-the-frost) darkens the unlit centre. The [18× holding ring](index.html#test=result&time=dawn&view=bulb&cut=78) should still read as a separate part. At [the same view under power](index.html#test=result&time=night&view=bulb&cut=78), sample both the darker top below the keeper and the broad lower face. Compare its lower edge to the adjacent liner at native and phone size. Measure full red, green and blue counts separately from the Y′ threshold. In [the channel test](INVESTIGATION.md#can-one-colour-saturate-while-the-glass-still-looks-round), a 6× prototype passed the brightness check while red reached 255 at 1,132 of the 1,224 points. Check the original display PNG before reducing or compressing it.

## Test the task light separately

Use [the controlled switch](index.html#beam) in a single sky. Trace the middle of the panel to the first leaf, then take 29 × 29 px linear patches there and at both other hits. Record the clean image before glow and two independent light groups for the visible lamp and the area source. Keep every patch fixed as the head moves. The right patch here takes 46.49%, 51.93% and 57.80% of the sum at three points. A moving dot without a corresponding shift in those readings would suggest an aim problem.

Test a second optical stack at the same pose before changing the room intensity. [The overhead comparison](index.html#test=above&time=night&view=beam&cut=50) clears the repeated reflections and reduces total linear brightness by 10.83% at the neutral aim, with only 0.15% difference in the measured panel contribution. A smaller halo and a dimmer page can have different causes. [Keep this distinction in the measurements](INVESTIGATION.md#does-the-book-still-receive-the-reading-light).
