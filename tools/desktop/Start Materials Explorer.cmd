@echo off
setlocal
set "MATERIALS_RENDERER_ARCHIVE=%~dp0dist\renderer-win32-x64.tar.gz"
if /i "%~1"=="--check" (
  "%~dp0app\node.exe" "%~dp0app\desk\materials\studio\composer\open.cjs" --check
  exit /b
)
start "Materials Explorer" /min "%~dp0app\node.exe" "%~dp0app\desk\materials\studio\composer\open.cjs" --home
