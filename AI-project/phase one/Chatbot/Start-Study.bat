@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python app.py --study --port 0
) else (
  py -3 app.py --study --port 0
)
if errorlevel 1 pause
