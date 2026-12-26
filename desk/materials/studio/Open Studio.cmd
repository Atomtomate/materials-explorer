@echo off
setlocal
title Nocturne Materials Studio
pushd "%~dp0" || exit /b 1
set "STUDIO_CHECK="
if /i "%~1"=="--check" set "STUDIO_CHECK=--check"
if /i "%~2"=="--check" set "STUDIO_CHECK=--check"
set "STUDIO_EDITOR="
if /i "%~1"=="--instrument" set "STUDIO_EDITOR=--instrument"
node "composer\open.cjs" %STUDIO_EDITOR% %STUDIO_CHECK%
if errorlevel 1 (
  echo.
  echo Studio needs Node.js 22 or later. See composer\README.md for setup.
  if not defined STUDIO_CHECK pause
  popd
  exit /b 1
)
popd
endlocal
