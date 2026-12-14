@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B -X utf8 gesture-kit\room.py %*
) else (
    py -3.12 -B -X utf8 gesture-kit\room.py %*
)
if errorlevel 1 pause
