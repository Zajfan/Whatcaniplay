#!/bin/bash
echo "Building What Can I Play executable..."
echo

# Activate virtual environment
source .venv/bin/activate

# Build executable with PyInstaller
echo "Creating executable with PyInstaller..."
pyinstaller --onefile --windowed --name="WhatCanIPlay" main.py

echo
echo "Build complete! Executable is located in the dist folder."
echo
