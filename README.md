# 股票数据分析系统

一个完整的美股数据分析系统，包含数据抓取、存储、分析和可视化功能。

## 📋 系统架构

### 后端技术栈
- **FastAPI** - 高性能Python Web框架
- **SQLModel/SQLAlchemy** - ORM数据库操作
- **MySQL** - 关系型数据库
- **Redis** - 缓存层
- **yfinance** - Yahoo Finance数据源
- **APScheduler** - 定时任务调度

### 前端技术栈
- **Vue 3 + TypeScript** - 现代化前端框架
- **Vite** - 快速构建工具
- **Ant Design Vue** - UI组件库
- **Pinia** - 状态管理
- **Vue Router** - 路由管理
- **ECharts** - K线图和数据可视化
- **Axios** - HTTP请求

## 🚀 快速开始

### 前置要求

1. **Python 3.11+**
2. **Node.js 18+**
3. **MySQL 8.0+**
4. **Redis 6.0+**（可选，但推荐）

### 第一步：配置数据库

#### 1. 创建MySQL数据库

```sql
-- 方法1：使用提供的SQL脚本
mysql -u root -p < backend/database/init.sql

-- 方法2：手动创建
CREATE DATABASE stock_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2. 配置后端环境变量

```bash
cd backend
copy .env.example .env
```

编辑 `.env` 文件：

```env
# 数据库配置（修改为你的实际配置）
DATABASE_URL=mysql+pymysql://root:你的密码@localhost:3306/stock_db?charset=utf8mb4

# Redis配置（如果没有Redis可以留空，系统会降级处理）
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
```

### 第二步：启动后端服务

#### Windows用户

```bash
cd backend

# 1. 安装依赖
install.bat

# 2. 启动服务
start.bat
```

#### Mac/Linux用户

```bash
cd backend

# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

后端服务将在 `http://localhost:8000` 运行
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

### 第三步：启动前端服务

#### Windows用户

```bash
cd frontend

# 1. 安装依赖
install.bat

# 2. 启动开发服务器
dev.bat
```

#### Mac/Linux用户

```bash
cd frontend

# 1. 安装依赖
npm install --registry=https://registry.npmmirror.com

# 2. 启动开发服务器
npm run dev
```

前端服务将在 `http://localhost:3000` 运行

## 📊 功能特性

### 1. 股票列表
- ✅ 分页浏览所有股票
- ✅ 按代码或名称搜索
- ✅ 显示股票基本信息（代码、名称、行业、市值等）
- ✅ 收藏/取消收藏功能

### 2. 股票详情
- ✅ 交互式K线图（蜡烛图）
- ✅ 成交量柱状图
- ✅ MA5/MA10/MA20均线
- ✅ 时间范围选择（3个月/1年/2年/全部）
- ✅ 缩放和拖拽查看
- ✅ 历史数据表格

### 3. 数据管理
- ✅ 自动定时更新（每天凌晨2点）
- ✅ 手动触发数据抓取
- ✅ 断点续爬支持
- ✅ 速率限制和重试机制
- ✅ Redis缓存热点数据

### 4. 自选股
- ✅ 本地存储（localStorage）
- ✅ 快速添加/移除
- ✅ 跨页面保持状态

## 🗂️ 项目结构

```
USstock/
├── backend/                    # 后端项目
│   ├── app/
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 应用配置
│   │   │   └── redis_client.py # Redis客户端
│   │   ├── models/            # 数据模型
│   │   │   └── database.py    # 数据库模型定义
│   │   ├── schemas/           # Pydantic Schema
│   │   │   └── stock.py       # 股票相关Schema
│   │   ├── services/          # 业务逻辑层
│   │   │   └── stock_service.py # 股票数据服务
│   │   ├── routers/           # API路由
│   │   │   └── stocks.py      # 股票API
│   │   ├── tasks/             # 定时任务
│   │   │   └── scheduler.py   # 任务调度器
│   │   └── main.py            # 应用入口
│   ├── database/              # 数据库脚本
│   │   └── init.sql           # 初始化SQL
│   ├── requirements.txt       # Python依赖
│   ├── .env.example           # 环境变量示例
│   ├── install.bat            # 安装脚本
│   └── start.bat              # 启动脚本
│
└── frontend/                  # 前端项目
    ├── src/
    │   ├── api/               # API接口
    │   │   └── stock.ts       # 股票API
    │   ├── components/        # 公共组件
    │   │   └── KLineChart.vue # K线图组件
    │   ├── layouts/           # 布局组件
    │   │   └── MainLayout.vue # 主布局
    │   ├── router/            # 路由配置
    │   │   └── index.ts
    │   ├── stores/            # Pinia状态
    │   │   └── stock.ts       # 股票状态
    │   ├── utils/             # 工具函数
    │   │   └── request.ts     # Axios封装
    │   ├── views/             # 页面视图
    │   │   ├── StockList.vue  # 股票列表页
    │   │   └── StockDetail.vue # 股票详情页
    │   ├── App.vue            # 根组件
    │   ├── main.ts            # 入口文件
    │   └── style.css          # 全局样式
    ├── package.json           # Node依赖
    ├── vite.config.ts         # Vite配置
    ├── tsconfig.json          # TypeScript配置
    ├── index.html             # HTML模板
    ├── install.bat            # 安装脚本
    └── dev.bat                # 启动脚本
```

## 🔧 API接口说明

### 基础URL
```
http://localhost:8000/api/v1
```

### 接口列表

#### 1. 获取股票列表
```
GET /stocks/list?page=1&page_size=20&keyword=AAPL
```

**响应示例：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": 1,
        "ticker": "AAPL",
        "name": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "market_cap": 3000000000000,
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  }
}
```

#### 2. 获取股票详情
```
GET /stocks/{ticker}
```

#### 3. 获取历史数据
```
GET /stocks/{ticker}/history?start_date=2020-01-01&end_date=2024-01-01&limit=1000
```

**响应示例：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "ticker": "AAPL",
    "count": 1000,
    "data": [
      {
        "id": 1,
        "date": "2024-01-01",
        "open": 185.5,
        "high": 187.2,
        "low": 184.8,
        "close": 186.5,
        "volume": 50000000,
        "dividends": 0,
        "stock_splits": 0
      }
    ]
  }
}
```

#### 4. 搜索建议
```
GET /stocks/search/suggest?q=AAP&limit=10
```

#### 5. 手动触发数据抓取
```
POST /stocks/fetch?tickers=AAPL,MSFT,GOOGL&period=10y
```

## ⚙️ 配置说明

### 后端配置（.env）

```env
# 应用配置
APP_NAME=Stock Analysis System
APP_VERSION=1.0.0
DEBUG=True

# 数据库配置
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/stock_db?charset=utf8mb4

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# API配置
API_PREFIX=/api/v1

# 数据抓取配置
DEFAULT_PERIOD=10y          # 默认抓取周期
BATCH_SIZE=5                # 批量抓取大小
REQUEST_DELAY=3             # 请求延迟（秒）
MAX_RETRIES=3               # 最大重试次数
```

### 前端代理配置（vite.config.ts）

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 🎨 UI主题定制

前端主题已在 `src/style.css` 中定义：

```css
:root {
  --primary-color: #111827;
  --primary-color-hover: #000000;
  --text-color-base: #1F2937;
  --text-color-2: #6B7280;
  --border-color: #E5E7EB;
}
```

## 📈 性能优化

### 后端优化
- ✅ 数据库索引优化（ticker, date）
- ✅ Redis缓存热点数据（5分钟-1小时）
- ✅ 分页查询减少内存占用
- ✅ 连接池管理（pool_size=10, max_overflow=20）
- ✅ 批量插入历史数据

### 前端优化
- ✅ 路由懒加载
- ✅ 图表数据按需加载
- ✅ 防抖搜索
- ✅ 组件级别代码分割

## 🔐 安全建议

### 生产环境部署

1. **修改CORS配置**
```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # 限制具体域名
    ...
)
```

2. **启用HTTPS**
3. **设置强密码**
4. **限制API访问频率**
5. **关闭DEBUG模式**

## 🐛 常见问题

### 1. 数据库连接失败
```
检查DATABASE_URL配置是否正确
确认MySQL服务已启动
确认数据库stock_db已创建
```

### 2. Redis连接失败
```
系统会自动降级，不使用缓存
如需使用Redis，请安装并启动Redis服务
```

### 3. 数据抓取失败
```
检查网络连接
yfinance可能受网络限制，建议使用代理
增加REQUEST_DELAY避免速率限制
```

### 4. 前端无法访问后端
```
确认后端服务已启动（http://localhost:8000）
检查vite.config.ts中的代理配置
查看浏览器控制台错误信息
```

### 5. K线图不显示
```
确认股票有历史数据
检查浏览器控制台是否有ECharts错误
尝试刷新页面
```

## 📝 开发指南

### 添加新股票

方法1：通过API手动触发
```bash
curl -X POST "http://localhost:8000/api/v1/stocks/fetch?tickers=NVO&period=10y"
```

方法2：修改默认列表
```python
# backend/app/services/stock_service.py
def get_default_tickers(self) -> List[str]:
    return [
        'AAPL', 'MSFT', 'GOOGL', 
        # 添加新的股票代码
        'NVO',  # Novo Nordisk
    ]
```

### 修改定时任务时间

```python
# backend/app/tasks/scheduler.py
scheduler.add_job(
    func=fetch_all_stocks_job,
    trigger=CronTrigger(hour=2, minute=0),  # 修改这里
    ...
)
```

### 自定义K线图样式

```vue
<!-- frontend/src/components/KLineChart.vue -->
// 修改ECharts配置项
const option = {
  // ... 自定义配置
}
```

## 📄 许可证

MIT License

## 👥 贡献

欢迎提交Issue和Pull Request！

## 📮 联系方式

如有问题，请提交GitHub Issue。

---

**祝使用愉快！** 🎉
