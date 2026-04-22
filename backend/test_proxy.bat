


@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Yahoo Finance Proxy Test
echo ========================================
echo.

REM Check virtual environment (support both .venv and venv)
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [ERROR] Virtual environment not found. Please run install.bat first.
    pause
    exit /b 1
)

echo.
echo Running tests...
echo.

python test_proxy.py

echo.
echo ========================================
pause
