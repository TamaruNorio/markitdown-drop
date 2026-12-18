@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
py -3 -m venv .venv
if errorlevel 1 goto failure
:install
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failure
echo Setup complete. Double-click start.bat to launch.
pause
exit /b 0
:failure
echo Setup failed. Install Python 3.10 or later and check the error above.
pause
exit /b 1
