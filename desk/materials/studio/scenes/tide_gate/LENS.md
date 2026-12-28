# Light inside the camera

[The harbour at night](index.html#view=harbour&mood=night&scatter=4) · [Compare night lenses](index.html#detail=lens&marks=lamp) · [Compare sunrise](index.html#detail=lens-dawn&marks=buoy) · [Earlier polariser study](GLARE.md)

Try **Solo** on the Pilot circuit. Switch the lens between Clear and 12%. The edge of the work lamp spills onto the dark post, while the actual light falling on the post stays fixed. Switch to all lights and choose dawn. A similar bright envelope now appears around a buoy. Much of that light comes from the adjacent sun glitter. The sea, the lamps and the cameras in these two trials all belong to the tenth harbour.

The lens is a separate instrument on the desk. A clear view remains the starting point. I like 4% at night. The lamps feel less like cutouts but the metal retains its sharp silhouette. I would start with Clear or 1% at dawn. The heavier spread obscures the edge of the nearest marker just where a pilot needs to see it.

## Measure around a source

These are means on the 0–255 display scale. The circles on the comparison show the precise annuli. Keep the centre of each bright source out of the aperture. The second row at dawn illustrates why an annulus around a source can also contain light from its neighbours.

| Aperture | Clear | 1% | 4% | 12% |
|---|---:|---:|---:|---:|
| Work lamp at night | 53.56 | 56.52 | 64.25 | 80.67 |
| Nearest buoy at night | 50.76 | 53.84 | 61.76 | 78.19 |
| Gate light at night | 84.91 | 87.42 | 94.34 | 109.55 |
| Outside the star at night | 87.13 | 87.29 | 87.74 | 88.92 |
| Wet boards at night | 28.69 | 28.70 | 28.75 | 28.89 |
| Water below the sun at dawn | 162.52 | 169.05 | 181.43 | 198.60 |
| Nearest buoy at dawn | 101.80 | 106.86 | 119.75 | 143.85 |
| Work lamp at dawn | 87.16 | 89.20 | 94.88 | 107.72 |
| Outside the star at dawn | 134.82 | 134.93 | 135.24 | 136.04 |

The work lamp and the star look equally emphatic from a distance. Isolating their light in the unfiltered night passes tells a different story. In a 47 px radius about (229,187), the Star group has a peak linear Y of 3.13 and a 99th percentile of 2.46. Within 23 px of (118,400), the corresponding Pilot readings are 11.75 and 10.96. The supports have different sizes, so use these values to judge the bright centres only. This is a reason to test a smaller, hotter heart in the jewel. A larger halo cannot supply that concentrating mechanism.

## How the test works

Talvala, Adams, Horowitz and Levoy discuss light redistributed within a camera in [Veiling Glare in High Dynamic Range Imaging](https://graphics.stanford.edu/papers/glare_removal/). A real lens can vary across the image. Our screen test assumes the same response centred at every pixel. The chosen spread is illustrative. No physical lens was calibrated.

1. Start with a denoised linear RGB image, before AgX. Clip small negative estimates to zero and record the mass removed in each channel. Apply the exposure once.
2. Keep a fraction `1 − f` at each pixel. Spread the fraction `f` with four positive, normalised kernels. Use the same rule for dark and bright pixels. Weights of 34%, 34%, 23%, and 9% correspond to angular widths of 0.125°, 0.48°, 1.32° and 3.75° at the optical axis. The weights sum to one.
3. At width `w`, focal length 32 mm and film width 36 mm, the requested scale is `s = (32w / 36) tan(angle)`. For each scale choose the nearest integer to `(sqrt(1 + 4s²) − 1) / 2` as the box radius, with a one-pixel minimum. Three centred box passes in each dimension give variance `r(r+1)` per axis. The camera model reflects at the outer half-pixel. That choice deliberately excludes bright objects outside the view.
4. Add the retained light and the spread fraction in the same linear space, then sample the calibrated display transform. A glint can exceed 3,000 in one raw channel. Clipping it at display white first would throw away most of its influence.

The [reference calculation](bench/glow.cjs) tests a uniform image, isolated impulses at edges and corners, symmetry, second moments and conservation. The largest relative change in the RGB sums for the dawn and night spreads was below 4 × 10⁻¹⁴. Comparing the clear reconstruction with the independent native PNG gave a mean difference of 0.283 display levels per channel at dawn and 0.397 at night.

The [desk](desk.js) reuses the angular kernels after adding the selected light groups. Their logarithmic samples have sixteen stops of additional range for light above display white. The [comparison](bench/lens.cjs) against the full linear inputs of the tenth harbour gave average absolute differences below 0.122 display levels at native 1,024 pixel width in all eight tests. The 95th percentile was one level throughout. The code also checks that a black input stays black. A new light combination requires a fresh spread. Changing just the percentage can reuse it.

## Replay

From the Studio directory, set `$out` to the joint render archive. These checks use the tenth fitting and its original seed 1827. The unfiltered measurements and the denoised linear images have different filenames.

```powershell
node scenes/tide_gate/bench/glow.cjs "$out" model-10 lens-10 dawn night
node scenes/tide_gate/bench/layers.cjs "$out/calibration" "$out/model-10" "$out/model-10/optics" 1 dawn night --draft
node scenes/tide_gate/bench/lens.cjs "$out" model-10 optics lens-10 night dawn
```

A single shift-invariant spread omits coating ghosts, chromatic flare, aperture diffraction, veiling from outside the frame and vignetting. Compare the same physical aperture across image sizes before attributing a change to the material. Air, glass and lens scatter can change the same pixel through different paths. The original measurements in the ledger always use the clear source files.
