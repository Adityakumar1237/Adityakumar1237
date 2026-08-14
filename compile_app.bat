@echo off
title ThreatVision Standalone Executable Compiler
color 0A

echo ====================================================================
echo             THREATVISION SECURITY APP - EXECUTABLE COMPILER
echo ====================================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo [ ERROR ] Python is not installed or not added to your system PATH.
    echo Please install Python (3.8 or higher) from https://www.python.org/
    echo and ensure "Add Python to PATH" is checked during installation.
    echo.
    pause
    exit /b 1
)

echo [ INFO ] Python installation detected.
echo [ INFO ] Upgrading pip...
python -m pip install --upgrade pip

echo [ INFO ] Installing external application requirements (matplotlib, reportlab)...
pip install matplotlib reportlab

echo [ INFO ] Checking for PyInstaller installation...
pyinstaller --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ INFO ] PyInstaller not found. Installing PyInstaller via pip...
    pip install pyinstaller
) else (
    echo [ INFO ] PyInstaller installation verified.
)

echo.
echo ====================================================================
echo               COMPILING APPLICATION (Please wait...)
echo ====================================================================
echo [ INFO ] Running PyInstaller build engine...
echo [ INFO ] Creating standalone package...
echo.

:: Run PyInstaller compilation
:: --onefile: Packages everything into a single .exe
:: --noconsole: Prevents command prompt from opening behind the Tkinter GUI
pyinstaller --onefile --noconsole --name="ThreatVision" --clean main.py

if %errorlevel% neq 0 (
    color 0C
    echo.
    echo [ ERROR ] Compilation failed. Please inspect build logs above.
    echo.
    pause
    exit /b 1
)

echo.
echo ====================================================================
echo                  COMPILATION COMPLETED SUCCESSFULLY
echo ====================================================================
echo [ SUCCESS ] Standalone client has been compiled successfully!
echo [ PATH ] Check the "dist" folder inside this directory:
echo          dist\ThreatVision.exe
echo.
echo Note: When running the compiled exe, it will automatically create
echo necessary "database", "logs", and "quarantine" folders in its active directory.
echo.
pause
