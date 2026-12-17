@echo off
cd /d "%~dp0"
echo ========================================
echo GazePilot AI - Windows 11 Setup
echo ========================================
py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3.11 was not found.
  echo Install Python 3.11 x64 from https://www.python.org/downloads/release/python-3119/
  echo During installation, enable Add Python to PATH.
  pause
  exit /b 1
)
py -3.12 -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -e ".[control]"
if errorlevel 1 goto failed
echo.
echo Setup complete. Double-click run_gazepilot.bat to open the dashboard.
pause
exit /b 0
:failed
echo Setup failed. Check the error above and the README troubleshooting section.
pause
exit /b 1
