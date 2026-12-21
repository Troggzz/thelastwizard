@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Khong tim thay .venv cua Phap Su V3.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -B tools\measure_solo_webcam.py %*
set "RESULT=%ERRORLEVEL%"
if "%~1"=="" pause
exit /b %RESULT%
