@echo off
setlocal
title CASTROX Optimizer v3 - CASTROX DEV
cd /d "%~dp0"

:: Ja esta como Administrador?
net session >nul 2>&1
if %errorLevel% equ 0 goto :run

echo.
echo  ============================================
echo   CASTROX Optimizer - Permissao necessaria
echo  ============================================
echo.
echo  Este programa precisa rodar como Administrador.
echo  Clique em SIM na janela do Windows (UAC).
echo.
timeout /t 2 >nul

powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs -WorkingDirectory '%~dp0'"
exit /b 0

:run
if not exist "%~dp0CASTROX-Optimizer.exe" (
    echo ERRO: CASTROX-Optimizer.exe nao encontrado nesta pasta.
    echo Copie a pasta CASTROX-Optimizer-v3 inteira para o pendrive.
    pause
    exit /b 1
)

start "" "%~dp0CASTROX-Optimizer.exe"
exit /b 0
