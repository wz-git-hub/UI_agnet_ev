@echo off
REM Bridge API Startup Script

cd /d C:\Users\Administrator\Documents\UI_agnet_ev

python --version >nul 2>&1
if errorlevel 1 (
    echo [Error] Python not found
    pause
    exit /b 1
)

netstat -ano | findstr :8643 >nul
if %errorlevel% equ 0 (
    echo [Info] Bridge API is already running on 8643
    pause
    exit /b 0
)

echo [Starting Bridge API...]
start /b python bridge.py

timeout /t 3 /nobreak >nul

curl -s http://127.0.0.1:8643/api/health
if %errorlevel% neq 0 (
    echo [Error] Service failed to start
    pause
    exit /b 1
)

echo [OK] Bridge API started successfully
pause
