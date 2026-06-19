@echo off
title Login GitHub - CASTROX
echo.
echo  ==========================================
echo   Login no GitHub (uma vez so)
echo  ==========================================
echo.
echo  1. Vai abrir o navegador OU mostrar um codigo
echo  2. Clique em Autorizar / Authorize
echo  3. Volte aqui quando aparecer "Logged in"
echo.
pause
gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key
if errorlevel 1 (
    echo ERRO no login.
    pause
    exit /b 1
)
echo.
echo  Login OK! Agora rode PUBLICAR-GITHUB.bat
pause
