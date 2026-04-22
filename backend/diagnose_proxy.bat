@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Proxy Diagnostic Tool
echo ========================================
echo.

if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [ERROR] Virtual environment not found.
    pause
    exit /b 1
)

echo.
python diagnose_proxy.py

echo.
echo ========================================
pause
