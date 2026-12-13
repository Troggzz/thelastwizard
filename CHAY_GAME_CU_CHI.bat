@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py --gesture
    if errorlevel 1 pause
    exit /b
)
py -c "import pygame, mediapipe, cv2" >nul 2>&1
if errorlevel 1 (
    echo Dang cai dat thu vien Pygame, MediaPipe, OpenCV...
    py -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Khong cai dat duoc thu vien. Hay kiem tra Internet va phien ban Python.
        pause
        exit /b 1
    )
)
py main.py --gesture
if errorlevel 1 pause
