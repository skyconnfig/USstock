# 后端依赖安装指南

## 问题说明

在Windows上安装pandas时可能会遇到编译错误，这是因为缺少C编译器。

## 解决方案

### 方法1：使用预编译包（推荐）

```bash
cd backend
venv\Scripts\activate

# 先安装预编译的pandas和openpyxl
pip install --only-binary :all: pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple

# 再安装其他依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方法2：直接运行安装脚本

```bash
cd backend
install.bat
```

脚本会自动处理预编译包的安装。

### 方法3：逐个安装（如果上述方法失败）

```bash
cd backend
venv\Scripts\activate

# 升级pip
python -m pip install --upgrade pip

# 安装核心依赖（这些不需要编译）
pip install fastapi==0.109.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install uvicorn[standard]==0.27.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install sqlalchemy==2.0.25 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install sqlmodel==0.0.14 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install pymysql==1.1.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install redis==5.0.1 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install yfinance==0.2.33 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install python-jose[cryptography]==3.3.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install passlib[bcrypt]==1.7.4 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install python-dotenv==1.0.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install pydantic==2.5.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install pydantic-settings==2.1.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install apscheduler==3.10.4 -i https://pypi.tuna.tsinghua.edu.cn/simple

# 最后安装pandas和openpyxl（使用预编译版本）
pip install --only-binary :all: pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方法4：使用conda（最稳定）

如果你安装了Anaconda或Miniconda：

```bash
conda create -n stock python=3.11
conda activate stock
conda install pandas openpyxl
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 常见错误及解决

### 错误1：numpy编译失败

**错误信息：**
```
ERROR: Failed to build 'numpy' when installing build dependencies
```

**解决：**
```bash
pip install --only-binary :all: numpy pandas -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 错误2：找不到vswhere.exe

**错误信息：**
```
WARNING: Failed to activate VS environment: Could not parse vswhere.exe output
```

**解决：** 使用预编译包（方法1）

### 错误3：网络连接超时

**解决：** 更换镜像源
```bash
# 清华源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 阿里云源
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

# 豆瓣源
pip install -r requirements.txt -i https://pypi.douban.com/simple/
```

### 错误4：权限不足

**错误信息：**
```
PermissionError: [WinError 5] 拒绝访问
```

**解决：** 以管理员身份运行命令行

## 验证安装

安装完成后，运行以下命令验证：

```bash
cd backend
venv\Scripts\activate

# 检查Python版本
python --version

# 检查关键包
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import pandas; print('Pandas:', pandas.__version__)"
python -c "import sqlmodel; print('SQLModel:', sqlmodel.__version__)"
python -c "import yfinance; print('yfinance:', yfinance.__version__)"
```

## 快速开始

安装成功后：

1. 配置数据库：复制 `.env.example` 为 `.env` 并修改配置
2. 初始化数据库：`mysql -u root -p < database/init.sql`
3. 创建管理员：`python create_admin.py`
4. 启动服务：`start.bat`

## 需要帮助？

如果以上方法都无法解决，请检查：
1. Python版本是否为3.11+
2. 是否有足够的磁盘空间
3. 防火墙是否阻止了下载
4. 尝试使用不同的网络环境
