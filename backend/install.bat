@echo off
chcp 65001 >nul
echo ========================================
echo 股票数据分析系统 - 后端启动脚本
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv" (
    echo [1/4] 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo [2/4] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 升级pip
echo [3/4] 升级pip...
python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

REM 安装依赖（使用国内镜像源）
echo [4/4] 安装依赖包...
echo 提示: 如果安装失败，请尝试以下命令手动安装:
echo   pip install --only-binary :all: pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
echo   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

pip install --only-binary :all: pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo.
    echo [警告] 预编译包安装失败，尝试普通安装...
    pip install pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
echo 正在安装其他依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

if %errorlevel% neq 0 (
    echo.
    echo [警告] 镜像源安装失败，尝试官方源...
    pip install -r requirements.txt
)

echo.
echo ========================================
echo 依赖安装完成！
echo ========================================
echo.
echo 请配置 .env 文件中的数据库连接信息
echo 然后运行 start.bat 启动服务
echo.
pause
