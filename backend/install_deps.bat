@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Install Missing Dependencies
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
echo Installing packaging module...
pip install packaging>=23.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

if %errorlevel% neq 0 (
    echo.
    echo Trying official source...
    pip install packaging>=23.0
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
pause
