# From the crown to the eyepiece

[Inspect the paired Cycles renders](index.html#physical) · [Return to the build notes](README.md) · [Open the saved checkpoint](plates/cut-checkpoint.webp)

## What is the instrument made of?

Two historical instruments guided this pass. The [Clockmakers’ Museum orrery, France, about 1800](https://collection.sciencemuseumgroup.org.uk/objects/co8557990) puts an independent planetary mechanism inside a glass globe with a constellation chart. Its enamel chapter ring keeps the clock reading separate. The [1542 Vopel armillary](https://collection.sciencemuseumgroup.org.uk/objects/co56291/german-armillary-sphere-1542) uses a broad engraved band to structure the sky. In this interpretation the two brilliant fiducials occupy the air space, gold marks sit deeper in the field and the mechanical index travels on the outside. The star map is original and schematic.

The [Whipple Museum’s Dollond instrument, accession 4466](https://collections.whipplemuseum.cam.ac.uk/objects/8999/) combines graduated brass, darkened brass, steel, a knurled adjustment and a vernier. Look at the faces of the two little locks, the broad end of the winding head and the darker grooves that interrupt its shine. The [Canadian Conservation Institute’s notes on brass](https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/care--brass-copper.html) describe coloured lacquers on scientific instruments and the effect of repeatedly polishing raised surfaces. Those are reasons to preserve the blue enamel, cool steel and dark recesses. All geometry and textures in this study are local. No external images or models are used.

## Optical stack

At the front pole of the checkpoint the angular term is zero and the backing wash is absent. Two nested shader mixes left 0.991 × 0.994 = 0.985054 of the weight on straight-through transparency. Glass received 0.009 × 0.994 = 0.008946, with 0.006 on the glossy branch. These are closure weights before shading. That construction attenuated the window at the price of an almost undistorted chart. See the [earlier finish](study.py) and [earlier shoulder shader](celestial.py).

The [physical version](optics.py) traces both interfaces of the glass wall. Around the viewing axis the outside radius is 107 mm and the return radius is 102 mm. Inside the return is air. The two closed skins have opposing normals. A scaled copy of the cut backs the bevels, so wall thickness varies locally. The glass sits on a ground flat. A blue backing closes the rear field. The transparent opening and shoulders all use the same absorbing medium. The large cuts remain planes, with different microfacet roughness for their polished centres and eased lips.

The index 1.51680 comes from [SCHOTT’s N-BK7 data sheet at 587.6 nm](https://media.schott.com/api/public/content/41e799d0bf874807a0bb8e702fbb75b5?v=54856406#page=1). Only the index was borrowed. This is a designed blue crown with much stronger colour absorption than clear N-BK7. A single RGB refraction index omits dispersion. For a bare air interface that index gives a normal-incidence Fresnel reflectance close to 4.22% and a critical angle about 41.24° from inside. Those are single-interface predictions. The projected window also depends on the second surface, oblique rays, room panels and path limits. See [PBRT on reflection, refraction and total internal reflection](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission).

Absorption uses the [Cycles volume convention](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/volume_coefficients.html) and [Beer’s law](https://pbr-book.org/4ed/Volume_Scattering/Transmittance). The coefficient in each channel is 0.048 × (1 − tint), with distance in millimetres. This gives (0.04224, 0.01512, 0.002496) per mm. A straight 5 mm path transmits about (0.810, 0.927, 0.988) before interfaces. A 20 mm path transmits about (0.430, 0.739, 0.951). Long internal paths become visibly cooler.

A separate treatment is a single low-index film on the clear cover. The [quarter-wave principle](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/) suggests choosing an index close to the square root of the substrate index and a thickness of 550 nm divided by four times that film index. A [published example of nanoporous silica](https://opg.optica.org/ol/abstract.cfm?uri=ol-30-12-1518) gives a feasible index of 1.23. Here that gives 111.8 nm in the [Cycles Glass BSDF thin film inputs](https://docs.blender.org/manual/id/5.2/render/shader_nodes/shader/glass.html). This experiment tests a modern coating on an imagined historical instrument. It is an RGB shader approximation, with no claim about historical fabrication, broadband performance or production tolerances.

## Metal and markings

[Machined finishes](machined.py) take the workpiece centre and lathe axis from the actual turned piece. The cross product of the axis with position relative to the centre follows a circular tool path. On a cylinder the feed runs along the shaft. On its end face it runs out from the centre. The object-space frame follows the moving rule. A separate directional highlight reacts to the feed. [PBRT’s microfacet discussion](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) explains how the distribution of surface slopes changes reflection with direction.

The first physical trial uses 0.215 mm of feed on end faces and 0.187 mm on barrels. Under magnification these would give only 36 and 42 cuts across the 7.8 mm view. The close study uses 0.060 and 0.052 mm with proportionally shallower grooves. These are choices for this instrument. A little chatter breaks up the reflected lines. The bump input uses a 0.0058 mm distance and strength 0.48. It affects shading only. Dark deposits persist in concavities. Raised edges and contact surfaces receive more polish. The bright limiting colour of exposed brass uses the linear RGB triplet (0.962, 0.713, 0.464) in [Arnold’s OpenPBR base examples](https://help.autodesk.com/cloudhelp/ENU/AR-Core/files/ac-shading/ac-surface-shaders/ac-openpbr-surface/arnold_user_guide_ac_openpbr_base_html.html). Deposits, age and contact patterns are procedural approximations.

The material tests keep the same evaluated vertices. They do not measure corrosion rates, abrasion or any changes to fit. The armillary cage has a fixed pose. The exterior rule is the moving part.

## At reading distance

[anOrdain’s account of the Struthers 248 dial](https://anordain.com/blogs/news/struthers-248-dial) describes firing narrow enamel cells around an intricate network of markers and polishing the dial flat. The register here uses a related construction. [The pocket builder](lettering.py) unwraps the cylinder, resolves the winding of the Cinzel outlines, cuts cells in the surface and wraps the stock back onto the instrument. The base of each cell sits 0.115 mm below its face. The 39 contrasting figures and 371 graduations finish 0.035 mm below the plane. The tick mouth has a 0.030 mm eased edge. The red inlay has a 0.045 mm bevel, sits 0.010 mm below the surrounding surface and ends 0.25 mm short of the zero stroke. The black stroke is the fiducial. The enamel triangle locates it.

[The surface model](enamel.py) uses a very fine powder pattern, shallow variations in the glaze and rare pits. Polish runs along the near edges of the two rules. The tinctures and wear are original, with no imported texture. The 1.76 index of the claret stone lies within [GIA’s range for garnet](https://www.gia.edu/garnet). The cup beneath it, dark reveal, bright lip and retaining jaws are geometry. A small secondary diffuse component approximates inclusions in the stone.

## A light that misses the blue scale

The [Metropolitan Museum’s Vallin watch](https://www.metmuseum.org/art/collection/search/194067) sets gold marks against a translucent blue champlevé chapter ring. The colour and the metal border do different jobs. The [maker’s comparison of enamel methods](https://anordain.com/blogs/news/regional-variations-in-enamel) distinguishes a machine-lapped surface from hand-ground layers. Its [account of the silver dial](https://anordain.com/blogs/news/the-model-1-fume-the-development-of-fume-enamel) describes how the blank’s dome varies enamel depth. The dark-to-bright change across this cylindrical band is an adaptation. The pocketed ivory figures and divider diamonds belong to this instrument.

At the 40° numeral the incident eye direction and cylinder normal imply an outgoing mirror direction close to (0.403, −0.528, 0.748) in world coordinates. It points below the bright room rectangles. The nominal reflection intersects y = 0 around z = 558 mm. The ground does not reflect an overhead panel straight at the camera. The two polished gold beads do, because the slope changes all the way around their cross sections. On the original face the base and coat shared a single bump normal. Away from the edge and occasional pinholes the midrange inputs gave about 0.272 base roughness and 0.248 coat roughness, coat weight 0.299 and IOR 1.51. The concentric feed on the metal barrel is 0.052 mm, just under 1.5 pixels along the axial direction at this crop.

The [roughness trial](plates/finish-rough.webp) broadens both lobes, where connected, by 0.125 on only the blue face, two wires, centre channel, carriage and foot. Their other inputs, the geometry and the rig stay fixed. For the [light probe](plates/finish-fired-strip.webp) only the illumination intentionally changes. A 20 × 205 mm rectangular source sits 245 mm away on the mirror ray at 40° and z = +2 mm along the ring axis. The probe exists only in the study renderer. [Microfacet roughness](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) changes the distribution around the reflection direction. The [Principled coat](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) also supports its own normal and absorption tint. We can therefore test which surface should show tool marks.

[The new cross section](lettering.py) has a 0.366 mm rise over two unequal half-cosines. It starts at axial −1.40 mm, peaks at +4.20 and ends at +6.60. Its steepest return tips the normal by 13.47°. The long rise carries all 36 engraved numbers and their matching fills. The final 2.4 mm return has 16 subdivisions. Set the normal analytically on the large polished surface, keeping radiused tick mouths and vertical cut walls independent. The marks stop at −1.52, so their geometry stays fixed. Sink the 36 diamonds into tangent planes on the raised surface. Turn a 0.115 mm deep cove in the bronze strip between two unchanged gold rolls. All of these changes remain inside the outer radius of 166.63 mm.

[The new shader](glaze.py) tests a translucent layer over cut silver. The metal and dielectric have separate normals. The pitch underneath is 0.146 mm. The outer lobe follows a shallower undulation with restrained wear along the margins. The tint approximates a thinner covering toward mid-band. This layered closure is an optical approximation. There is no separate silver mesh or measured pigment spectrum. No shader on the grip has changed.

## Matching the geometry and lighting

For the reference room crops use the 06:15 lamp-off rig, seed 23, AgX Medium High Contrast at +1 EV, five transmission and six total bounces, three glossy and two diffuse bounces, indirect clamp 7, denoising on, adaptive sampling off. The paired room plates show the upper left 528 × 432 pixels of a 1280 × 720 gate at 32 samples per pixel. The 18× proof re-registers a smaller field at (388, 302), 88 × 64 pixels in the original 1664 × 936 camera. It holds the eye and lens fixed, narrows the sensor to 1.980769 mm with the 32-pixel guard and renders 1648 × 1216. Only the guard is removed for the final 1584 × 1152 plate. The 12-sample setting reproduces the supplied inspection condition. The 5× part view uses the same camera and a 222 × 194 logical crop at (332,188) for 1110 × 970 pixels after guard removal, 24 samples. The separate 18× surface trials use a guarded 896 × 640 subwindow at 24 samples. Only the diagnostic strip trial adds a lamp. Only the unfiltered diagnostic omits denoising. The rest of the room uses the original scene builders.

| Geometry | Cut checkpoint | Finer sampling |
| --- | ---: | ---: |
| Evaluated triangles in 02 | 567,524 | 1,537,314 |
| Glass only | 10,428 | 117,660 |
| Metal, enamel and seats | 524,772 | 1,387,330 |
| Upper glass silhouette, worst sampled error at 1280 px | 0.15852 px | 0.01421 px |
| Bearing cheek, maximum inward chord error | 0.006506 mm | 0.001627 mm |
| Bush, maximum inward chord error | 0.005087 mm | 0.001272 mm |
| Fixed dial, maximum inward chord error | 0.003125 mm | 0.000781 mm |

[The verification](check_physics.py) projects the evaluated glass in the room camera and compares its outermost point against an analytic projected sphere at 1,441 directions above the horizon. The test deliberately excludes the flat seat. The three round metal checks recover the largest gap between vertices around the specified outer circle and calculate the sagitta of that chord. These are geometric measurements before rasterization. The matched density images barely differ at room size. Changes in shading on curved edges can also reflect the original material’s dependence on local mesh convexity. The mesh trial alone cannot give a material more depth.

The first density change resamples 421 of the 573 meshes. It holds the two tick arrays and 150 optical objects fixed. The following glass, coating, stellar and metal shader trials use identical evaluated vertices and triangles. The finishing pass changes the two rule faces, 39 numbers, two groups of ticks and zero inlay. It also refines three jaw lines, the two luminous seats, the connecting lead and the sampling of pearls and sky inclusions. The flat fired checkpoint has 1,735,698 triangles. The profile test raises the fixed rule to 1,829,640 triangles in the assembly, equal to the first glaze pass. The final four-sided shoulder cuts on the applied diamonds remove dense edge modifiers. Including the lower roll, the production count is 1,819,324 triangles. See [the verified comparison](INVESTIGATION.md#what-is-in-the-final-build).

### Commands from Studio

Use the [local runtime setup](README.md#reproduce-from-studio). Run the shell lines in sequence. Omit `--plates` to leave the evidence untouched.

```powershell
& $python -B -m scenes.studies.star_glass.check_physics
& $python -B -m scenes.studies.star_glass.check_roll
& $python -B -m scenes.studies.star_glass.check_dial
& $python -B -m scenes.studies.star_glass.render room --register --trial fired --threads 4 --plates
& $python -B -m scenes.studies.star_glass.render transit vernier dial --samples 32 --trial fired --threads 4 --plates
& $python -B -m scenes.studies.star_glass.render room --register --trial glaze --threads 4 --plates
& $python -B -m scenes.studies.star_glass.render room --joint --threads 4 --plates
foreach ($test in 'fired','rough','rolled','glaze','pins','final') {
    & $python -B -m scenes.studies.star_glass.render room --register --surface $test --threads 4 --plates
}
& $python -B -m scenes.studies.star_glass.render room --register --surface fired --strip --threads 4 --plates
& $python -B -m scenes.studies.star_glass.render room --register --surface fired --raw --threads 4 --plates
foreach ($test in 'checkpoint','density','refraction','coating','combined') {
    & $python -B -m scenes.studies.star_glass.render room --trial $test --detail --width 1280 --samples 32 --threads 4 --plates
}
foreach ($test in 'checkpoint','density','metal') {
    & $python -B -m scenes.studies.star_glass.render knurl --trial $test --width 888 --samples 40 --threads 4 --plates
}
& $python -B -m scenes.studies.star_glass.render room --register --threads 4 --plates
```

The room comparisons keep the scene’s finite path lengths, indirect clamping and denoising. Those settings limit caustics and repeated reflections. The two luminous beads have a shaped emission profile over a polished body. The chart and tiny flecks are 3D geometry with authored emission. No 2D star, glare or reflection is composited over the image. The stock compositor applies its global fog glow.
