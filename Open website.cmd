@echo off
setlocal
cd /d "%~dp0"
set "ENV=.venv"
if exist "..\tmp\siteenv\Scripts\python.exe" set "ENV=..\tmp\siteenv"
if not exist "%ENV%\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto failed
)
"%ENV%\Scripts\python.exe" -c "import flask_wtf,waitress,requests" >nul 2>&1
if errorlevel 1 (
  "%ENV%\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
"%ENV%\Scripts\python.exe" preview.py
if errorlevel 1 goto failed
exit /b
:failed
echo Please check Python and the setup messages above.
pause
