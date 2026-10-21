@echo off
title Vanity Mirror - All Services Launcher
echo ========================================================
echo         STARTING VANITY MIRROR + ADMIN + NGROK
echo ========================================================
echo.

REM Step 1: Start User Mirror on Port 5000
echo [1/3] Starting User Mirror Website (Port 5000)...
start "1. User Mirror (Port 5000)" cmd /k "cd /d %~dp0app && python app.py"

REM Step 2: Start Admin Panel on Port 5001
echo [2/3] Starting Admin Panel (Port 5001)...
start "2. Admin Dashboard (Port 5001)" cmd /k "cd /d %~dp0admin && python app.py"

REM Step 3: Start Ngrok Public Tunnel
echo [3/3] Starting Ngrok Tunnel...
start "3. Ngrok Public Tunnel" cmd /k "cd /d %~dp0 && python run_tunnel.py"

echo.
echo ========================================================
echo               ALL SERVICES ARE NOW RUNNING!
echo ========================================================
echo * User Mirror:   http://localhost:5000
echo * Admin Panel:   http://localhost:5001 (Password: @Ankush121)
echo * Public Link:   https://overshoot-immortal-recount.ngrok-free.dev
echo ========================================================
echo.
pause
