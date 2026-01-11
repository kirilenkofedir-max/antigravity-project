@echo off
:: Set clean environment
setlocal
:: Change to current directory explicitly to handle spaces in path
cd /d "%~dp0"

echo ===================================================
echo   Lumina Tarot | Universal Launcher (v1.3)
echo ===================================================
echo [1/3] Closing old processes...
taskkill /f /im python.exe /t >nul 2>&1
taskkill /f /im node.exe /t >nul 2>&1
timeout /t 2 >nul

echo [2/3] Launching Bot Server...
:: Using relative paths with quotes to handle spaces correctly
start "Lumina-BOT" cmd /k "title Lumina-BOT && set PYTHONUNBUFFERED=1 && ".\venv\Scripts\python.exe" -m src.main"

echo [3/3] Launching Tunnel...
echo Password is: 145.224.101.99
start "Lumina-TUNNEL" cmd /k "title Lumina-TUNNEL && echo Password is: 145.224.101.99 && npx localtunnel --port 8000 --subdomain chubby-camels-sneeze"

echo ===================================================
echo   DONE! Check for two new open windows.
echo ===================================================
pause
