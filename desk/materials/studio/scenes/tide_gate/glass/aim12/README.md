# T4 · Model 12 reflection check

The evidence is in [glass/lock12](D:/Constellate-render-cache/TideGate/glass/lock12). The [field note](D:/Constellate-render-cache/TideGate/glass/lock12/RESULT.md) describes the result and limitations. The [path measurements](D:/Constellate-render-cache/TideGate/glass/lock12/paths.json) and [crop measurements](D:/Constellate-render-cache/TideGate/glass/lock12/proof.json) are separate.

## Assembly

**prepare.py** pins the 244 Python files from the joint model-12 snapshot and checks the published day-test manifest. **pack.py** invokes the frozen CLI argument parser and assembly routine for dawn, night and day. Factory reset and device configuration remain in the original assembly. Only the glass fitting call changes. The single call selects the snapshot’s own cool_return.build(scene, "field"). The host still installs the −1.10 rad bow and the 21° / 8.2° dawn source. The inlet camera retains the original 32 mm lens and 36 mm horizontal sensor.

~~~text
--fit drift ledge smalt octant kite cartridge
--fittings pivots meridians valve staff buoys stand cleat reader
--craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses boarding race ridge petals departure tracery torrent loggia cleatlight breakers foils causeway limb sight bow belts inspection
--focus chord --spectrum quiet --sub 4 --linear-print --dawn-key 21 8.2
~~~

Each private NPZ contains evaluated triangles in local crown metres. One additional indexed mesh contains the earlier +0.803 rad meridian saved by the bow assembly. It only enters separate ray tests. Both meridians are never present together in a visibility test. No test restores the old object on the mounted instrument. Only meshes with visible surfaces enter the obstruction tests. Pure volume boundaries cannot block the geometric ray. The actual dawn crop includes all the original participating media.

## Measurements

**paths.py** retains every triangle that can intersect the eye-to-globe region or a conservative 12° cone from the 410 mm sphere towards the source. It tests the evaluated triangle surfaces with the Blender BVH on CPU. Vertex normals are interpolated on smooth triangles. The small return uses the actual flat geometry. **meter.py** registers the camera samples and follows the reflected and refracted paths.

* The dawn comparison holds the current harbour fixed. It uses both 22.5° and 21° for the azimuth, at the same 8.2° elevation. Each return subpixel samples an equal-solid-angle disc. The fine test uses 12 × 12 subpixels and eight rings of 32 source directions. A coarser 8 × 8 grid with 144 directions tests convergence. The two meridian meshes are tested against the same remaining surfaces. The reference is a counterfactual on model 12. It does not substitute the former harbour.
* An ideal mirror hits the geometrical disc when its outgoing error is within the source radius. Separately, a single-scatter GGX estimate integrates D × F × G / (4 n·v) over each visible portion of the disc and projected face. It assumes alpha = 0.12², dielectric Fresnel at index 1.52 and height-correlated Smith masking. Read the resulting ratios as relative response estimates. It omits multiple scattering, the surrounding sky, the print curve, denoising and the camera filter.
* The moon test follows both front refractions, a specular reflection from either rear interface and the exit towards the moon. At the nearest registered ray it checks an additional 384 directions through the exit aperture. The counts from the two paths can overlap. They must not be added as distinct visible pixels. The two rear surfaces and the 0.78° source radius remain unchanged.
* The daylight check uses the smooth shoulder’s predicted solar reflection as a separate control. **regions.py** fixes the eastern return and neighbouring glass samples before crop inspection. After excluding hardware, a square annulus extends four pixels around the projected return with a one-pixel guard.
* **crop.py** renders only the current 21° exposure through the shared FIFO. The sole extra camera argument is the half-open border [376, 472) × [176, 256) measured from the top left of the 1280 × 720 sensor. **audit.py** checks the snapshot, three assemblies, contacts, sockets, prior accepted registration, raw Combined, denoised linear master and native 16-bit AgX output. It does not open any blind key.

## Check the archived crop without replacing the proof

From the nested Studio folder use Python with NumPy and Pillow. The command below checks all three assemblies and both registrations against the existing proof, reads the native crops and prints measurements to the terminal. It needs both `lock9` and `lock12` on the original evidence volume. It does not open a blind key.

~~~powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
& $python -B -m scenes.tide_gate.synthesis.aim
~~~

The [comparison of the same bright pixels](../../synthesis/HARBOUR.md#does-the-glint-survive-the-new-sun) separates display clipping from linear intensity.

## Rerun

Run in the nested Studio root. Use the existing lab for verification only. For a fresh repeat, change LAB in a private copy of prepare.py to an unused sibling of lock12 and create the temp folder. The render command refuses to overwrite an existing crop.

~~~powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:NOCTURNE_PYTHON = $python
$env:NOCTURNE_DEVICE = 'CUDA'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:TEMP = $env:TMP = 'D:/Constellate-render-cache/TideGate/glass/lock12'
& $python -B -u -m scenes.tide_gate.glass.aim12.prepare
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.aim12.pack
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.aim12.study
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.aim12.regions
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.aim12.crop
& $python -B -u -m scenes.tide_gate.glass.aim12.audit
~~~

Only the crop command invokes a render. The last command checks the geometry and images without Blender and **writes `proof.json`**. Keep it in the new lab when repeating the study.
