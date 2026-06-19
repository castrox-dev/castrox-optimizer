@echo off
title CASTROX Optimizer - ZIP Portatil
cd /d "%~dp0"
set RELEASE=%~dp0..\CASTROX-Optimizer-v3
set ZIP=%~dp0..\CASTROX-Optimizer-v3-portable.zip

if not exist "%RELEASE%\CASTROX-Optimizer.exe" (
    echo Execute BUILD.bat primeiro!
    pause
    exit /b 1
)

powershell -Command "Compress-Archive -Path '%RELEASE%\*' -DestinationPath '%ZIP%' -Force"
echo.
echo ZIP criado: %ZIP%
pause
