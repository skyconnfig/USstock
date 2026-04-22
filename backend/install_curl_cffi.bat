@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Install curl_cffi Dependency
echo ========================================
echo.

REM Activate virtual environment (support both .venv and venv)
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
echo Installing curl_cffi...
pip install curl_cffi>=0.5.10 -i https://pypi.tuna.tsinghua.edu.cn/simple

if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Mirror installation failed, trying official source...
    pip install curl_cffi>=0.5.10
)

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo You can now restart the backend service.
pause
