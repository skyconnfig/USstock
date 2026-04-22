@echo off
chcp 65001 >nul
echo ========================================
echo 股票数据分析系统 - 一键启动脚本
echo ========================================
echo.

echo 启动顺序：
echo 1. 启动后端服务
echo 2. 启动前端服务
echo.

:start_backend
echo [1/2] 正在启动后端服务...
start cmd /k "cd /d backend && call start.bat"

echo.
:start_frontend
echo [2/2] 正在启动前端服务...
start cmd /k "cd /d frontend && call dev.bat"

echo.
echo ========================================
echo 系统已启动！
echo ========================================
echo 后端访问地址: http://localhost:8000
echo 前端访问地址: http://localhost:3000
echo API文档地址: http://localhost:8000/docs
echo.
echo 按任意键退出...
pause >nul
