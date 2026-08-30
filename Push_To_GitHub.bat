@echo off
title Push ClimaScore to GitHub
color 0B
echo ========================================================
echo         PUSH CLIMASCORE PROTOTYPE TO GITHUB
echo ========================================================
echo Repository: https://github.com/tiwarialok26/ClimaScore
echo.

cd /d "%~dp0"

:: Check if git is available
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Git is not installed on this system.
    echo [INFO] Installing Git now via Windows Package Manager...
    winget install --id Git.Git -e --source winget
    echo.
    echo Please close and re-run this script once Git finishes installing!
    pause
    exit /b
)

echo [1/5] Initializing Git repository...
if not exist ".git" (
    git init
)

echo [2/5] Configuring Git user...
git config user.name "tiwarialok26"
git config user.email "tiwarialok26@users.noreply.github.com"

echo [3/5] Setting up remote repository...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/tiwarialok26/ClimaScore.git
git branch -M main

echo [4/5] Staging files (ignoring node_modules and builds)...
git add .

echo [5/5] Creating commit...
git commit -m "feat: ClimaScore full prototype - climate intelligence property due diligence"

echo.
echo ========================================================
echo Pushing to GitHub (https://github.com/tiwarialok26/ClimaScore)...
echo If a GitHub login window opens, please click 'Sign in with your browser'.
echo ========================================================
echo.
git push -u origin main --force

if %errorlevel% equ 0 (
    echo.
    echo ========================================================
    echo  SUCCESS! Prototype pushed to GitHub successfully!
    echo  View repository: https://github.com/tiwarialok26/ClimaScore
    echo ========================================================
) else (
    echo.
    echo [NOTE] If push failed due to authentication, you can also use your GitHub Personal Access Token (PAT).
)

echo.
pause
