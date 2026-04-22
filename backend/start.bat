@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo 股票数据分析系统 - 启动后端服务
echo ========================================
echo.

REM 激活虚拟环境（支持 .venv 和 venv）
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo [错误] 虚拟环境不存在，请先运行 install.bat
    pause
    exit /b 1
)

REM 检查.env文件
if not exist ".env" (
    echo [警告] .env 文件不存在，使用默认配置
    echo 请复制 .env.example 为 .env 并修改配置
    echo.
)

REM 启动服务
echo 正在启动 FastAPI 服务...
echo 访问地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
