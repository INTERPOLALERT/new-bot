@echo off
echo ============================================================
echo   DEX Trading Bot v6.0 - Setup
echo ============================================================
echo.
echo Installing dependencies...
echo.

python -m pip install --upgrade pip
python -m pip uninstall -y web3
python -m pip install web3==7.6.0 requests python-dotenv pyyaml

echo.
echo ============================================================
echo   Setup complete!
echo ============================================================
echo.
pause
