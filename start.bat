@echo off
setlocal
cd /d "%~dp0"
if defined MARKITDOWN_PYTHON goto configured
if exist "%~dp0.venv\Scripts\python.exe" goto local
python app.py %*
if errorlevel 1 pause
exit /b
:local
"%~dp0.venv\Scripts\python.exe" app.py %*
if errorlevel 1 pause
exit /b
:configured
"%MARKITDOWN_PYTHON%" app.py %*
if errorlevel 1 pause
