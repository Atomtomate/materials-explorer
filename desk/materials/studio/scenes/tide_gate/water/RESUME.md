# T3 water paused at the project owner’s request

Resume only on request. The registered indigo stair and louvred lamp are accepted. Keep the original quiet ripples. The last verified study is [lee/report.json](lee/report.json), including the second phase and corrected wind estimate. Its raw checks passed. No changes were made to the harbour or existing cameras.

The new [visitor](visitor/) camera study is unfinished. The private model-13 host, copied boundary mesh and evaluated nearby bounds are in D:/Constellate-render-cache/TideGate/water/visitor. The shelf daylight assembly and registry restoration passed before the worker was stopped while waiting for the GPU. Neither daylight nor dawn rendered. No active job or agent remains.

Next, restart the original shelf controls from materials-explorer/desk/materials/studio in PowerShell. Use one FIFO worker at a time.

```powershell
$base = 'D:/Constellate-render-cache/TideGate/water/visitor'
$env:TEMP = $env:TMP = $env:TMPDIR = $base
$env:PYTHONPATH = (Resolve-Path '../../../../desk/materials/studio/.work/blender').Path + ';' + $PWD.Path
$env:NOCTURNE_PYTHON = 'D:/Miniconda/envs/myenv/python.exe'
$env:PYTHONUTF8 = '1'
& $env:NOCTURNE_PYTHON -B -u -m cycles_device scenes/tide_gate/water/visitor/photo.py --name shelf --moods day dawn *> "$base/shelf-resume.log"
```

Search numerically for an elevated perspective keeping the four wet steps, staff, dry steps and surrounding water legible. An independent flat Snell estimate suggests ((-.08, -.08, 2.43), (2.98, 4.73, .12), 34.) as a starting point only. Check daylight glint and the buoy near the top. Compare the selected view to shelf at 1024 × 576 with the original 40 samples, seed 1827, water-bend on, ripple, quiet, 21° / 8.2° dawn at 68. Use the same command with --name landing --pose PATH instead of --name shelf, with the VIEWS triple under camera in a JSON object and a fresh log. Judge native photos, seek a blind read, and leave one or two precise VIEWS tuples with evidence and restore instructions. Keep work inside water/visitor and the matching D cache. No joint edits or publication.
