@echo off
echo ====================================
echo Vehicle Telemetry - Server Startup
echo ====================================
echo.
echo Starting server on port 5000...
echo.
echo IMPORTANT: Keep this window OPEN!
echo.
echo After server starts, open browser to:
echo http://127.0.0.1:5000/
echo.
echo ====================================
echo.

python test_simulation.py

echo.
echo Server stopped.
pause
