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
& $interpreter -B -u @args
exit $LASTEXITCODE
