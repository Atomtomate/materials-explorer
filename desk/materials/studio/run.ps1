$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$work = Join-Path $PSScriptRoot '.work'
New-Item -ItemType Directory -Force -Path $work | Out-Null
$env:PYTHONPATH = (@($PSScriptRoot, (Join-Path $work 'blender'), $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP=$work
$env:TMP=$env:TEMP
$env:BLENDER_USER_RESOURCES="$pwd\.work\user"
$env:CUDA_CACHE_PATH="$pwd\.work\cuda"
$env:OPTIX_CACHE_PATH="$pwd\.work\optix"
$env:PYTHONDONTWRITEBYTECODE="1"
$interpreter = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } elseif ($IsLinux -or $IsMacOS) { 'python3' } else { 'python' }
# New render jobs share the Studio policy. Leave probes, packed-file replay
# and device benchmarks in control of their own explicit choices.
$moduleName = if ($args.Count -gt 1 -and $args[0] -eq '-m') { $args[1] } else { '' }
$scriptName = if ($args.Count -gt 0) { ([string]$args[0]).Replace('\','/') -replace '^\./','' } else { '' }
if ($moduleName -match '^scenes\.(studies\.|edition\.|trial\.build$)' -or
    ($scriptName -match '\.py$' -and $scriptName -notmatch '(^|/)(cycles_device|composer/worker|scenes/qa/(devices|reopen))\.py$')) {
    & $interpreter -B -u -m cycles_device @args
} else {
    & $interpreter -B -u @args
}
exit $LASTEXITCODE
