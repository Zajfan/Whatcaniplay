@echo off
echo Building What Can I Play executable...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Build executable with PyInstaller (without icon)
echo Creating executable with PyInstaller...
pyinstaller --onefile --windowed --name="WhatCanIPlay" --clean main.py

echo.
echo Build complete! Executable is located in the dist folder.
echo.
pause
