@echo off
title DEX Trading Bot v6.0
color 0A

echo ============================================================
echo   DEX TRADING BOT V6.0 - WPLS FIX APPLIED!
echo ============================================================
echo.
echo Starting bot with Python...
echo.

:: Check if files exist
if not exist "gui_v6.py" (
    echo ❌ gui_v6.py not found!
    echo.
    echo Make sure you're running this from Desktop\final_v6
    echo.
    pause
    exit /b 1
)

if not exist "main_v6.py" (
    echo ❌ main_v6.py not found!
    echo.
    echo Make sure all files were copied correctly.
    echo Try running final_download_v6.bat again.
    echo.
    pause
    exit /b 1
)

python gui_v6.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================================
    echo   ERROR: Failed to start bot
    echo ============================================================
    echo.
    echo Possible fixes:
    echo   1. Run setup_v6.bat to install dependencies
    echo   2. Run fix_web3_v6.bat to fix web3 errors
    echo   3. Check console output above for specific error
    echo.
    pause
)
