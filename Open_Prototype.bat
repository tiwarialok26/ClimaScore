@echo off
title ClimaScore Prototype Launcher
color 0A
echo ========================================================
echo          CLIMASCORE - CLIMATE RISK INTELLIGENCE
echo ========================================================
echo.

cd /d "%~dp0"

:: 1. Check if backend is running on port 8000
netstat -ano | findstr :8000 | findstr LISTENING >nul
if %errorlevel% equ 0 goto backend_running

echo [STARTING] Starting Backend API on port 8000...
start "ClimaScore_Backend" /min cmd /c "cd /d %~dp0backend && py -m uvicorn app.main:app --port 8000 --host 127.0.0.1"
goto check_frontend

:backend_running
echo [OK] Backend API is already active on port 8000.

:check_frontend
:: 2. Check if frontend is running on port 3000
netstat -ano | findstr :3000 | findstr LISTENING >nul
if %errorlevel% equ 0 goto frontend_running

echo [STARTING] Starting Next.js Frontend server on port 3000...
start "ClimaScore_Frontend" /min cmd /c "cd /d %~dp0frontend && npm run dev"

echo.
echo Waiting for ClimaScore prototype to initialize...
set attempts=0

:wait_loop
ping 127.0.0.1 -n 2 >nul
netstat -ano | findstr :3000 | findstr LISTENING >nul
if %errorlevel% equ 0 goto ready

set /a attempts+=1
if %attempts% geq 35 goto timeout_ready
<nul set /p =.
goto wait_loop

:frontend_running
echo [OK] Frontend server is already active on port 3000!
echo Opening http://localhost:3000 in your browser...
start http://localhost:3000
goto finish

:ready
echo.
echo.
echo ========================================================
echo   [SUCCESS] ClimaScore Prototype is LIVE!
echo   Opening: http://localhost:3000 in your browser...
echo ========================================================
echo.
start http://localhost:3000
goto finish

:timeout_ready
echo.
echo.
echo [INFO] Opening browser now...
start http://localhost:3000

:finish
ping 127.0.0.1 -n 3 >nul
exit
