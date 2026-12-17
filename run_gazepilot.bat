@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Virtual environment not found. Run INSTALL_WINDOWS.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m eyetrax.app.eye_control --camera 0 --model-file profiles/default_gaze_model.pkl --dwell-seconds 1.1
if errorlevel 1 pause
