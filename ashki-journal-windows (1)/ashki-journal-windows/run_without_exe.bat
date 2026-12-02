@echo off
cd /d "%~dp0"
echo Starting Ashki Journal. Close this window to stop it.
where py >nul 2>nul
if not errorlevel 1 (
  py -3 ashki_journal.py
  exit /b
)
python ashki_journal.py
if errorlevel 1 (
  echo Python was not found. Install it from python.org first.
  pause
)
