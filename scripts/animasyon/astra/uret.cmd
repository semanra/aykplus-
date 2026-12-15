@echo off
setlocal
set "arg="
if /i "%~1"=="doku-hazir" set "arg=-DokuHazir"
powershell.exe -NoProfile -File "%~dp0uret.ps1" %arg%
exit /b %errorlevel%
