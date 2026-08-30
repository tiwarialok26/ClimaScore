@echo off
title ClimaScore Prototype Launcher
color 0A
echo ========================================================
echo          CLIMASCORE - CLIMATE RISK INTELLIGENCE
echo ========================================================
echo.
echo Checking server status...

cd /d "%~dp0frontend"

:: Check if port 3000 is active
netstat -ano | findstr :3000 | findstr LISTENING >nul
if %errorlevel% equ 0 (
    echo [OK] ClimaScore server is already running!
    echo Opening http://localhost:3000 in your browser...
    start http://localhost:3000
) else (
    echo [STARTING] Starting ClimaScore Next.js Server on port 3000...
    start "ClimaScore Server" cmd /c "npm run dev"
    echo Waiting for server to initialize...
    timeout /t 3 /nobreak >nul
    echo Opening http://localhost:3000 in your browser...
    start http://localhost:3000
)

echo.
echo ========================================================
echo   Prototype running at: http://localhost:3000
echo   Local Network link:   http://192.168.29.239:3000
echo ========================================================
echo.
timeout /t 5
