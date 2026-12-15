@echo off
setlocal
title 08-semantic-image-search
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "APP_PYTHON=%~dp0.venv\Scripts\python.exe"
if exist "%APP_PYTHON%" goto launch
set "APP_PYTHON=%~dp0..\.venv\Scripts\python.exe"
if exist "%APP_PYTHON%" goto launch
set "APP_PYTHON=%LOCALAPPDATA%\CV_AI_E\venv\Scripts\python.exe"
if exist "%APP_PYTHON%" goto launch
if /i "%~1"=="--check" exit /b 1
echo No Python environment. Opening offline examples. See README.md for live setup.
start "" "%~dp0web\index.html"
exit /b 0

:launch
"%APP_PYTHON%" "%~dp0scripts\launch.py" --port 8108 --kind images %*
set "APP_EXIT=%ERRORLEVEL%"
if "%APP_EXIT%"=="0" exit /b 0
echo.
echo App could not start. Read the error above or see README.md.
pause
exit /b %APP_EXIT%
