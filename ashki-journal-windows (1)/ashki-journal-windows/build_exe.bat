@echo off
setlocal
cd /d "%~dp0"
echo Building Ashki Journal for Windows. This takes a minute or two.
echo.
set "PY="
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto pipfail
%PY% -m PyInstaller --noconfirm --clean --onefile --noconsole --name AshkiJournal --icon ashki-journal.ico --add-data "app;app" ashki_journal.py
if errorlevel 1 goto buildfail
if not exist "dist\AshkiJournal.exe" goto buildfail
echo.
echo Done! Your app is here: dist\AshkiJournal.exe
echo Double-click it to open Ashki Journal.
pause
exit /b 0
:nopython
echo Python was not found. Install it from python.org, tick "Add python.exe to PATH", then run this again.
pause
exit /b 1
:pipfail
echo Could not install PyInstaller. Check your internet connection and try again.
pause
exit /b 1
:buildfail
echo The build did not finish. Copy the messages above and send them to Claude so it can be fixed.
pause
exit /b 1
