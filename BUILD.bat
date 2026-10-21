@echo off
title CASTROX Optimizer - Build
cd /d "%~dp0"
echo.
echo  CASTROX - DEV Optimizer v3.0 Build
echo  ==================================
echo.

python make_icon.py 2>nul
python -m PyInstaller build.spec --noconfirm
if errorlevel 1 (
    echo ERRO no build!
    pause
    exit /b 1
)

set RELEASE=%~dp0..\CASTROX-Optimizer-v3
if exist "%RELEASE%" rmdir /s /q "%RELEASE%"
xcopy /E /I /Y "dist\CASTROX-Optimizer" "%RELEASE%"
copy /Y "INICIAR-CASTROX.bat" "%RELEASE%\" >nul 2>&1
copy /Y "LEIA-ME-v3.txt" "%RELEASE%\" >nul 2>&1

echo.
echo  Build concluido!
echo  Pasta: %RELEASE%
echo  Execute CASTROX-Optimizer.exe como Administrador
echo  Ou use INICIAR-CASTROX.bat
echo.
pause
