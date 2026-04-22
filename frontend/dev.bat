@echo off
chcp 65001 >nul
echo ========================================
echo 股票数据分析系统 - 启动前端服务
echo ========================================
echo.

REM 检查依赖
if not exist "node_modules" (
    echo [提示] 未检测到依赖，先运行 install.bat 安装依赖
    pause
    exit /b 1
)

echo 正在启动 Vite 开发服务器...
echo 访问地址: http://localhost:3000
echo.
call npm run dev

pause
