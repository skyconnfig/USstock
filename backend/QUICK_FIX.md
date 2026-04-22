# 快速修复指南 - 3步解决代理问题

## 🚀 快速开始（3步完成）

### 步骤 1: 安装 curl_cffi

双击运行以下文件之一：
- `install_curl_cffi.bat` （推荐）

或在命令行执行：
```bash
cd backend
venv\Scripts\activate
pip install curl_cffi>=0.5.10
```

### 步骤 2: 检查 .env 配置

打开 `backend/.env` 文件，确保包含：

```env
USE_PROXY=True
PROXY_HTTP=http://127.0.0.1:7890
PROXY_HTTPS=http://127.0.0.1:7890
```

**注意**: 端口号需要根据你的代理软件调整：
- Clash: 7890
- V2Ray: 10809
- Shadowsocks: 1080

### 步骤 3: 重启服务

双击运行：
- `start.bat`

或在命令行执行：
```bash
cd backend
start.bat
```

---

## ✅ 验证是否成功

### 方法 1: 查看启动日志

启动后应该看到：
```
INFO:app.core.proxy:代理已启用（通过环境变量）:
INFO:app.core.proxy:  HTTP/HTTPS: http://127.0.0.1:7890
```

### 方法 2: 运行测试脚本

双击运行：
- `test_proxy.bat`

所有测试应该显示 ✓ 通过。

### 方法 3: 实际下载测试

在前端界面尝试下载几只股票数据，应该能成功。

---

## ❌ 如果仍然失败

### 检查清单

- [ ] curl_cffi 是否正确安装？运行 `pip list | findstr curl_cffi`
- [ ] 代理软件是否在运行？
- [ ] 代理端口是否正确？
- [ .env 文件中 USE_PROXY 是否为 True？

### 查看详细错误

查看后端控制台输出，找到类似这样的错误：
```
ERROR:app.services.stock_export_service:  ✗ 批次下载失败: ...
```

根据错误信息：
- **curl_cffi/session 错误**: 重新安装 curl_cffi
- **proxy/connect 错误**: 检查代理配置
- **Too Many Requests**: 等待几分钟后重试

### 获取帮助

运行测试脚本并保存输出：
```bash
test_proxy.bat > test_result.txt
```

将 `test_result.txt` 发给技术支持。

---

## 📝 常用命令速查

```bash
# 激活虚拟环境
cd backend
venv\Scripts\activate

# 安装依赖
pip install curl_cffi

# 检查已安装的包
pip list | findstr curl_cffi

# 运行测试
python test_proxy.py

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🔧 高级配置

### 修改重试策略

编辑 `app/services/stock_export_service.py`:

```python
self.batch_size = 5      # 每批股票数量
self.min_delay = 3       # 最小延迟（秒）
self.max_delay = 6       # 最大延迟（秒）
self.max_retries = 3     # 最大重试次数
```

### 测试代理连接

```python
from app.core.proxy import test_proxy_connection, proxy_config
result = test_proxy_connection(proxy_config)
print(f"代理测试: {'成功' if result else '失败'}")
```

---

## 📚 更多文档

- [详细修复说明](PROXY_FIX.md)
- [完整技术文档](FIX_SUMMARY.md)
- [原始代理配置指南](PROXY_SETUP.md)
