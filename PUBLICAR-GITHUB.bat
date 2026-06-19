@echo off
title Publicar CASTROX no GitHub
cd /d "%~dp0"

gh auth status >nul 2>&1
if errorlevel 1 (
    echo Nao logado! Execute GITHUB-LOGIN.bat primeiro.
    pause
    exit /b 1
)

for /f "delims=" %%i in ('gh api user -q .login') do set GHUSER=%%i
echo Usuario GitHub: %GHUSER%

git diff --cached --quiet
if errorlevel 1 (
    git -c user.name="%GHUSER%" -c user.email="%GHUSER%@users.noreply.github.com" commit -m "CASTROX Optimizer v3.0.0 - release inicial"
)

gh repo view "%GHUSER%/castrox-optimizer" >nul 2>&1
if errorlevel 1 (
    echo Criando repositorio castrox-optimizer...
    gh repo create castrox-optimizer --public --source=. --remote=origin --description "CASTROX Optimizer - Otimizador Windows portatil CASTROX DEV" --push
) else (
    git push -u origin main 2>nul || git push -u origin master 2>nul
    if errorlevel 1 (
        git branch -M main
        git push -u origin main
    )
)

echo.
echo  Publicado em: https://github.com/%GHUSER%/castrox-optimizer
pause
