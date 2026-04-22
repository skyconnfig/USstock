# 快速开始指南

## 🚀 5分钟快速启动

### 前置条件检查

在开始之前，请确保已安装：
- ✅ Python 3.11+
- ✅ Node.js 18+
- ✅ MySQL 8.0+
- ✅ Redis（可选）

### 步骤1：初始化数据库

打开MySQL命令行或工具，执行：

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS stock_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;
```

或者使用提供的SQL文件：
```bash
mysql -u root -p < backend/database/init.sql
```

### 步骤2：配置后端

```bash
cd backend
copy .env.example .env
```

编辑 `backend/.env` 文件，修改数据库密码：
```env
DATABASE_URL=mysql+pymysql://root:你的密码@localhost:3306/stock_db?charset=utf8mb4
```

### 步骤3：安装并启动后端

**Windows用户：**
```bash
cd backend
install.bat    # 安装依赖
start.bat      # 启动服务
```

**Mac/Linux用户：**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

验证后端启动成功：访问 http://localhost:8000/docs

### 步骤4：安装并启动前端

打开新的终端窗口：

**Windows用户：**
```bash
cd frontend
install.bat    # 安装依赖
dev.bat        # 启动服务
```

**Mac/Linux用户：**
```bash
cd frontend
npm install --registry=https://registry.npmmirror.com
npm run dev
```

验证前端启动成功：访问 http://localhost:3000

### 步骤5：开始使用

1. 打开浏览器访问 http://localhost:3000
2. 查看股票列表
3. 点击股票代码查看详情和K线图
4. 收藏感兴趣的股票

---

## 📊 首次数据抓取

系统启动后会自动抓取默认股票的历史数据。如需手动触发：

### 方法1：通过API文档
1. 访问 http://localhost:8000/docs
2. 找到 `POST /api/v1/stocks/fetch`
3. 点击 "Try it out"
4. 点击 "Execute"

### 方法2：通过curl命令
```bash
curl -X POST "http://localhost:8000/api/v1/stocks/fetch?period=10y"
```

### 方法3：等待定时任务
系统会在每天凌晨2点自动更新数据

---

## 🔧 常见问题排查

### 问题1：后端启动失败

**错误信息：** `ModuleNotFoundError`
**解决方案：**
```bash
cd backend
venv\Scripts\activate  # Windows
# 或
source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
```

### 问题2：数据库连接失败

**错误信息：** `Can't connect to MySQL server`
**解决方案：**
1. 确认MySQL服务已启动
2. 检查 `.env` 中的数据库配置
3. 确认数据库 `stock_db` 已创建

### 问题3：前端无法访问后端

**错误信息：** `Network Error` 或 CORS 错误
**解决方案：**
1. 确认后端已启动（访问 http://localhost:8000/health）
2. 检查 `frontend/vite.config.ts` 中的代理配置
3. 清除浏览器缓存并刷新

### 问题4：K线图不显示

**解决方案：**
1. 确认该股票有历史数据
2. 打开浏览器控制台查看错误
3. 尝试手动触发数据抓取

### 问题5：Redis连接失败

**说明：** Redis是可选的，连接失败不影响系统运行，只是没有缓存功能

**如需启用Redis：**
```bash
# Windows（需要安装Redis）
# Mac
brew install redis
brew services start redis

# Linux
sudo apt-get install redis-server
sudo systemctl start redis
```

---

## 💡 使用技巧

### 1. 添加更多股票

编辑 `backend/app/services/stock_service.py`：

```python
def get_default_tickers(self) -> List[str]:
    return [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',
        'META', 'NVDA', 'JPM', 'V', 'WMT',
        'DIS', 'NFLX', 'BA', 'IBM', 'INTC',
        # 添加你想要的股票代码
        'NVO', 'ASML', 'TM',  # 示例
    ]
```

### 2. 修改数据更新频率

编辑 `backend/app/tasks/scheduler.py`：

```python
# 改为每6小时更新一次
scheduler.add_job(
    func=fetch_all_stocks_job,
    trigger=CronTrigger(hour='0,6,12,18', minute=0),
    ...
)
```

### 3. 调整分页大小

前端修改 `StockList.vue`：
```typescript
const pageSize = ref(50)  // 改为每页50条
```

### 4. 自定义K线图周期

前端修改 `StockDetail.vue`，添加更多选项：
```vue
<a-radio-button :value="2000">5年</a-radio-button>
```

---

## 🎯 下一步

- 📖 阅读完整的 [README.md](README.md) 了解更多功能
- 🔍 探索 API 文档：http://localhost:8000/docs
- 🎨 自定义UI主题：修改 `frontend/src/style.css`
- 📊 添加更多技术指标到K线图
- 🔔 实现价格提醒功能

---

**有问题？** 查看 [README.md](README.md) 的常见问题部分或提交Issue。
