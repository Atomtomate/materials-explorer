# The meridian terraces

## Install

In a fresh Tide Gate assembly call the [loggia fitting](../../loggia.py) after the hill, spring terraces and ridge.

```python
from . import loggia
result['loggia'] = loggia.build(s)
```

Omit this call or use `state='control'` for the original. Disable **T0 · Loggia · Meridian terraces** in both render and viewport to reverse the addition within the same scene. There are five meshes and 4,653 faces, about 0.44% of the 1,050,277 base faces in model-9. All 9,566 triangles use existing passive materials. The script leaves the old meshes, lights, Watch switches, sky, lens and air alone.

## What changed

The [painted day](../../art/day.png), [dawn](../../art/dawn.png) and [night](../../art/night.png) views give the astronomical dial a deep rim, the small copper roof a separate outline and the terraces a descending profile. The saved model-8 and model-9 views showed two plantings in the way of the smaller dome. The closer one actually grows on the spring roof 13 m in front of it. I retained both plantings and the original domes.

- A turned bronze case, bowed balcony, deep cornice and octagonal lightning tower give the clock a second plane in the sun. A finial on the smaller cupola rises above the leaves.
- A low three-arched parapet runs along the projecting stair over the western spring pier. The eastern rail stays open for the shrubs.
- Layered limestone, shallow bands of shale, five cypresses and two small bent pines continue the ridge towards the bridge.

A straight version of the parapet exposed only 29 sampled points to the day key in the local test. Turning it along the stair, sloping its face and opening up the opposite end brought that to 147. I also rejected a round end pier that covered the eastern bed and steep overhanging cliff faces that shaded the chalk.

## Geometry and light access · 28 December 2026

The [check](check.py) imports the frozen **model-9/code** host, applies its saved fittings, then loads only the new module from the working tree. It assembles the day scene on the CPU. The three key directions come from the corresponding saved model-9 records. No image is rendered.

For the 1024 × 576 inlet, each count below is the number of pixel-centre rays landing on a warm City stone face with a clear path to the centre of the directional source. The finishes counted are cream, ivory, sand, bluff and chalk. Counts compare the same area where the new geometry becomes visible. The final column includes newly cast shadow on those finishes elsewhere within the survey, columns 310–589 and rows 25–287.

| Direction | Original | With loggia | Additional warm stone samples after shadows |
| --- | ---: | ---: | ---: |
| Day | 397 | 1,545 | +1,148 |
| Dawn | 75 | 336 | +261 |
| Night | 1,358 | 3,095 | +1,664 |

The daytime count on the clock alone rises from 34 to 67. The east crag carries most of the new lit area. The wider row range here includes the lower crag, adding 71 fitted daytime samples to the initial 1,474 count. The new geometry also shades parts of the old blue stone return on the west. A separate optical probe crosses all four glass interfaces and excludes rays that hit the jewel. All 1,590 clear background samples in the central 180 mm radius still reach the blue stone with no additional direct shadows there.

All five meshes connect to existing masonry or rock by direct contact or through another fitted piece. The nearest new vertex projects 21.29 px clear of the glass's right tangent. Tests against the frame, steam envelope, tide scale, instrument cylinders and spring water found no shared pixel-centre rays. The doubled sampling grid preserved the large roof, small roof, dial and armillary. A post covers 1 of 1,234 drum-window samples and foliage covers 12 of 426 Watch stair and pier samples, about 3.25 px² together at the reference size.

## Repeat from Studio

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP='D:/Constellate-render-cache/TideGate/loggia'
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Force $env:TEMP | Out-Null
if ((Get-CimInstance -ClassName Win32_OperatingSystem).FreeVirtualMemory -gt 3MB) {
    & $python -B -u scenes/tide_gate/bench/loggia/check.py
}
```

FreeVirtualMemory is in KiB. This starts one check above 3 GiB free. It writes `verified.json` in the scratch folder. Use `--quick` for the local terrace only or `--map` for a coarse text survey.

## Inspect the harbour

Compare the same inlet crop, columns 355–590 and rows 30–270, at the same seed and exposure. Check that the bronze rim still separates from the dark case and that the small upper stair remains readable at night. Look for sun on the eastern return, small openings along the spring wall and clean water in the arch. Check the right edge of the globe for a change in the west wall's shadow. The geometric counts measure direct access only. Grazing angles at dawn, coloured metal reflections, foliage transmission, soft shadows, atmosphere and bounce light still need visual judgement.

