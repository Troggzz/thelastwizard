@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py
    if errorlevel 1 pause
    exit /b
)
py -c "import pygame" >nul 2>&1
if errorlevel 1 (
    echo Dang cai dat thu vien Pygame...
    py -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Khong cai dat duoc Pygame. Hay kiem tra ket noi Internet va Python.
        pause
        exit /b 1
    )
)
py main.py
if errorlevel 1 pause
