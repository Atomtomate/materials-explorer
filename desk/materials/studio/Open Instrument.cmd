@echo off
setlocal
set "CHECK_ONLY="
if /i "%~1"=="--check" set "CHECK_ONLY=--check"
call "%~dp0Open Studio.cmd" --instrument %CHECK_ONLY%
exit /b %errorlevel%
