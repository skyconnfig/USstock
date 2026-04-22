
@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo Quick Proxy Port Test
echo ========================================
echo.

if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo [ERROR] Virtual environment not found.
    pause
    exit /b 1
)

echo Testing common proxy ports...
echo.

python -c "import socket; ports=[7890, 10809, 1080, 20170, 10808]; [print(f'Port {p}: {\"OPEN\" if socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect_ex((\"127.0.0.1\", p)) == 0 else \"CLOSED\"}') for p in ports]"

echo.
echo ========================================
echo Please tell me which port your proxy uses
echo ========================================
pause
