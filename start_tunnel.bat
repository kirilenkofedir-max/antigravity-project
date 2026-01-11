@echo off
setlocal
echo ===================================================
echo   Lumina Tarot | Tunnel Service (Auto-Restart)
echo ===================================================
echo Subdomain: chubby-camels-sneeze
echo Port: 8000
echo.
echo IMPORTANT: If you see 503, just wait 5 seconds and refresh.
echo The tunnel will automatically restart if it loses connection.
echo.

:loop
echo [%time%] Starting tunnel...
npx localtunnel --port 8000 --subdomain chubby-camels-sneeze
echo.
echo [%time%] Tunnel disconnected. Restarting in 5 seconds...
timeout /t 5 >nul
goto loop
