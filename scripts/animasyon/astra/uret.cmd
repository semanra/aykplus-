@echo off
setlocal
pushd "%~dp0..\.." || exit /b 1
if not exist "build\tmp" mkdir "build\tmp"
set "TEMP=%CD%\build\tmp"
set "TMP=%TEMP%"
set "BLENDER_USER_CONFIG=%TEMP%\config"
set "BLENDER_USER_CACHE=%TEMP%\cache"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "BL=C:\Program Files\Blender Foundation\Blender 5.3"
set "SAHNE=--background --factory-startup --gpu-backend opengl build/animasyon/karakter.blend --python-exit-code 1 --python"
if /i "%~1"=="doku-hazir" goto render
"%BL%\blender.exe" %SAHNE% scripts/animasyon/yuzey_disa.py || goto hata
"%BL%\5.3\python\bin\python.exe" scripts/animasyon/lif.py 4096 || goto hata
:render
"%BL%\blender.exe" %SAHNE% scripts/animasyon/sema_malzeme.py || goto hata
if not defined ACILAR powershell.exe -NoProfile -File scripts\animasyon\karsilastir.ps1 || goto hata
popd
exit /b 0
:hata
popd
exit /b 1
