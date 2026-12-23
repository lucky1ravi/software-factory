@echo off
rem Starts the factory app on this computer. Needs Python 3.11 or newer.
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py -3
if not exist .venv\Scripts\python.exe %PY% -m venv .venv || goto :failed
.venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check --require-hashes -r requirements-app.txt || goto :failed
set PYTHONPATH=src
.venv\Scripts\python.exe -m factory.web %*
if errorlevel 1 goto :failed
exit /b 0
:failed
echo.
echo The app did not start. Send the lines above to whoever helps you.
pause
exit /b 1
