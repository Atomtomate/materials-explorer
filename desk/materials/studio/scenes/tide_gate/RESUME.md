# Coordinator checkpoint · 28 December 2026

**Paused at the project owner’s request for the next review.** Resume only on an explicit request. No background work is scheduled. All seven Tide Gate chats and the three scene workers stopped. Return to the same chats when useful. The independent Writer and Judge have their own remits.

## What to open

- [Current viewer](index.html#view=harbour&mood=dawn) uses **model-13-desk**, 1152 × 648, 48 samples, with the three hours, glare and eight circuits. Artificial sources stay off by day, on at dawn and night. Working edition only. [Decisions](LEDGER.md) and [the writer’s synthesis](synthesis/README.md) are separate.
- Current 268-plate build includes [the 21° lamp comparison](index.html#detail=lamp-return&zoom=slot), [split sky](index.html#detail=sky-light-dawn&zoom=west), [wind shelter](index.html#detail=lee) and [second pattern](index.html#detail=lee-shift). [Methods](OPENINGS.md) and [T3 results](water/lee/README.md). The [full browser checks](bench/check.cjs) passed on 28 December for both versions. Each covered 268 images, all eight isolated circuits, restoring a view and five sizes. The native folder covered 245 links and the portable file covered 163. The 268-plate portable copy was packed at `D:/Constellate-render-cache/TideGate/joint/portable/The Tide Gate.html` with SHA-256 `28f7037517ee808af05383738c641695b01190bfa74f7502940e66ba2e86205e`. The archived file hash matched before testing.
- [The 14 introductory experiments](../../concepts/transport/index.html) and their research library are already built. [Concept art and prompts](art/PROMPTS.md) are references. Preserve the futuristic steampunk setting. Keep the extra distant fog layer for later.

## Exact interruption

The shared GPU ran the day and dawn frames of **model-14**. The night job was cancelled while waiting, before any night output. The code snapshot is frozen. Do not edit that snapshot or overwrite the two finished exposures. The only changes from model 13 are the outer landscape, runner contact material and waterfall treatment. All three are still trials.

On resumption, from the nested `materials-explorer` repository in PowerShell, check that no one else has supplied night. Run the missing frame only.

```powershell
Set-Location 'desk/materials/studio'; $env:NOCTURNE_PYTHON='D:/Miniconda/envs/myenv/python.exe'; $env:PYTHONPATH=(Resolve-Path -LiteralPath '../../../../desk/materials/studio/.work/blender').Path; $env:PYTHONIOENCODING='utf-8';
$studio = (Get-Location).Path
$joint = 'D:/Constellate-render-cache/TideGate/joint'
$run = Join-Path $joint 'model-14'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OIDN_NUM_THREADS = '3'
$env:BLENDER_USER_RESOURCES = "$joint/temp/user"
$env:TMP = $env:TEMP = "$joint/temp"
if (Get-ChildItem -LiteralPath $run -Filter 'night*' -File) { throw 'Review existing night files first' }
Push-Location -LiteralPath "$run/code"
try {
  $env:PYTHONPATH = "$pwd;$studio;$env:PYTHONPATH"
  & $env:NOCTURNE_PYTHON -B -u -m scenes.tide_gate.expose $run night --width 1024 --samples 40 --groups --bounces 5 --fit drift ledge smalt pairedglass kite cartridge --fittings pivots meridians valve staff buoys stand cleat reader --craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses boarding race ridge petals departure tracery torrent loggia cleatlight breakers foils causeway limb sight bow belts inspection wetfoot seated outboard fetch crossing moor firstwatch pools whipping alongwake hinterland cataract --focus ripple --spectrum quiet --linear-print --water-bend --dawn-key 21 8.2
} finally { Pop-Location }
```

Open the matching model-13 and model-14 prints. Use the actual runners, waterfall, gap between light towers and the eastern observatory to decide. These are simultaneous changes. Report that limitation.

```powershell
& $env:NOCTURNE_PYTHON -B -u scenes/tide_gate/bench/alongwake/paired.py "$joint/../alongwake" "$joint/model-13/night-print.exr" "$joint/model-14/night-print.exr"
node scenes/tide_gate/bench/cataract/meter.cjs "$joint/model-13/night" "$joint/model-14/night"
node scenes/tide_gate/bench/check.cjs "$joint/portable"
node scenes/tide_gate/bench/check.cjs "$joint/portable" --portable
```

After leaving the snapshot, reset the Python path to Studio and the Blender package before working on live code. Keep GPU auto selection and the shared FIFO. Never remove another job’s ticket. Start new variants in fresh folders under the joint cache, with matching code and receipts.

## Decisions awaiting the next ledger entry

- Keep the original quiet waves and `--water-bend` without shortcut or mapped emission. Full louvred inspection light at dawn and night. The deepest strip at dawn gains 13.69 display levels, wet oak under 0.04. Three to sixteen edge reversals when all fine ripples are suppressed. Keep the fixed older dust study at its original 22.5° with its original gate. The new sight is for 21° and 8.2° elevation.
- Trial `--craft cloudlight` in the next new snapshot. The lobe-1 test holds the angular integral of one sky component. Both glass shoulders gain 3–4 levels at dawn. The actual east-facing irradiance changes. See [measurements](OPENINGS.md).
- Day and dawn favour the added landscape. Contact luminance on the runners rose 12.6% and 8.3%. The waterfall foot improved but the upper curve lost depth at dawn. See `joint/fall-r14.png`. No final acceptance until the night comparison.
- Local scene workers stopped before new candidates. Cascade saved [a crest refinement](bench/spate/RESUME.md). Ferry should explore a livelier diagonal outer wake after `alongwake`, protecting the first 1.12 m at each runner. Cliff city should look at foreground flowers, rock, moisture and pilot reflections near `quay.marsh`, preserving the existing Spray garden object and dust paths. The latter two made no new edits.

## Resume the original investigation chats

Read the linked checkpoint before reopening a chat. A short prompt is enough. “Resume your Tide Gate stream from your RESUME.md. Keep the accepted baselines and shared files intact. Report the next matched result for my review.” Reopen only unfinished streams. No need to wake glass or dust unless the new assembly changes the witnesses.

| Stream | Checkpoint | Original session |
| --- | --- | --- |
| Air | [T1](air/RESUME.md) · retain drift, check angular tradeoff at the buoy | Local session |
| Sky | [T2](sky/RESUME.md) · the new lower cloud edge has promising small daylight and dawn crops | Local session |
| Water | [T3](water/RESUME.md) · additional elevated visitor view to count the four depths | Local session |
| Glass | [T4 accepted](glass/aim12/README.md) · cool backing and small return | Local session |
| Star | [T5](signal/RESUME.md) · I prefer cobalt at full size and marginally preferred the 8 mm centre over 5 mm before reading the key. Test the ivory and facets | Local session |
| Fluids | [T6](fluids/RESUME.md) · evaluate louvres, calibrated bubbles and legibility from the sides | Local session |
| Dust | [T7 accepted](dust/APERTURE.md) · keep uneven lint, recheck with the final sight | Local session |

## Later work

Do the review before promoting any more fittings. Use a new snapshot including any new subdirectories for the star and other options. Recheck direct solar paths, dust, glass and the 303 ivory marks, natural-only day and independent all-off controls. Produce the final layered renders and packed scenes only after approval of the integrated image. Build the desk, compare the light mix with separate off renders, run the two reader checks, document the replay in README and the S9/I13 workstreams and finish local delivery. Nothing published.

**Separate Star Glass caution.** The previous room baseline is chapter 10. Its packed CUDA replay finished during shutdown. The 06:15 frame with lamps off passed at maximum channel error 1 and mean 0.00013340. The midnight frame with lamps on exceeded tolerance with maximum 4 and mean 0.00030967. Do not mark the packed proof complete or ship it yet. Inspect the differing pixels, device and denoising with the same nine packed images. From Studio with live Python paths and `$env:STAR_GLASS_CACHE='D:/Constellate-render-cache/StarGlass'`, the original command is `node scenes/qa/packed.cjs --chamber ch10 --render`. Preserve the original comparison and do not relax thresholds blindly. Later, the prepared dry run is `node ../../../.work/sg-ship-ch10.cjs ch10 --verify`. Leave chapter 11 parked. No room polish or backend development is requested.
