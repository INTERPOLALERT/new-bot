@echo off
title Fix Web3 Installation - v6
color 0C

echo ============================================================
echo   FIX WEB3 CORRUPTED INSTALLATION
echo ============================================================
echo.
echo This will fix the "~eb3" corrupted package error
echo.
echo Steps:
echo   1. Uninstall corrupted web3
echo   2. Clean pip cache
echo   3. Reinstall web3 (stable version)
echo.
pause

echo.
echo [1/4] Uninstalling corrupted web3...
python -m pip uninstall -y web3
echo ✓ Done

echo.
echo [2/4] Cleaning pip cache...
python -m pip cache purge
echo ✓ Done

echo.
echo [3/4] Removing corrupted package folder...
if exist "C:\Python312\Lib\site-packages\~eb3" (
    rmdir /S /Q "C:\Python312\Lib\site-packages\~eb3"
    echo ✓ Removed ~eb3 folder
) else (
    echo ⊘ ~eb3 folder not found (that's OK)
)

echo.
echo [4/4] Installing web3 (stable version 7.6.0)...
python -m pip install web3==7.6.0
echo ✓ Done

echo.
echo ============================================================
echo   FIX COMPLETE!
echo ============================================================
echo.
echo The "~eb3" warning should be gone now.
echo.
echo Next steps:
echo   1. Close this window
echo   2. Run START_V6.bat again
echo.
pause
