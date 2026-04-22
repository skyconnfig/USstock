@echo off
chcp 65001 >nul
echo ========================================
echo 股票数据分析系统 - 前端安装脚本
echo ========================================
echo.

REM 检查Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js
    pause
    exit /b 1
)

echo [1/2] Node.js 版本:
node --version
echo.

echo [2/2] 安装依赖包...
call npm install --registry=https://registry.npmmirror.com

echo.
echo ========================================
echo 依赖安装完成！
echo ========================================
echo.
echo 运行 dev.bat 启动开发服务器
echo.
pause
