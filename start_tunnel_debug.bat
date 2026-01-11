@echo off
setlocal
echo ===================================================
echo   Lumina Tarot | Tunnel Service (DEBUG MODE)
echo ===================================================
echo.
echo 1. Checking Node.js version...
call node -v || (echo ERROR: Node.js not found! & pause & exit /b)
echo.
echo 2. Checking NPX version...
call npx -v || (echo ERROR: NPX not found! & pause & exit /b)
echo.
echo 3. Attempting to start tunnel on port 8000...
echo (If this fails immediately, the subdomain might be taken)
echo.

:loop
echo [%time%] Starting tunnel...
:: Using 'call' to ensure it returns to the script on some systems
call npx localtunnel --port 8000 --subdomain chubby-camels-sneeze
echo.
echo [%time%] Tunnel disconnected or failed. 
echo 5 second cooldown...
timeout /t 5
goto loop
