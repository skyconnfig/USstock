# 代理配置优化说明

## 问题描述

新版 yfinance (>=0.2.33) 不再支持传入自定义的 `requests.Session`，而是使用 `curl_cffi` 来处理网络请求。之前代码中传入自定义 session 会导致以下错误：

```
Yahoo API requires curl_cffi session not <class 'requests.sessions.Session'>. 
Solution: stop setting session, let YF handle.
```

## 解决方案

### 1. 安装 curl_cffi 依赖

运行以下命令安装新依赖：

```bash
# 方法1：使用快速安装脚本
cd backend
install_curl_cffi.bat

# 方法2：手动安装
cd backend
venv\Scripts\activate
pip install curl_cffi>=0.5.10
```

### 2. 代理配置方式变更

**之前的方式（已废弃）：**
```python
session = get_yfinance_session(proxy_config)
yf.download(..., session=session)  # ❌ 不再支持
```

**新的方式：**
```python
# 通过环境变量配置代理（在 proxy.py 中自动设置）
os.environ['HTTP_PROXY'] = settings.PROXY_HTTP
os.environ['HTTPS_PROXY'] = settings.PROXY_HTTPS

# yfinance 会自动使用 curl_cffi 并读取环境变量
yf.download(...)  # ✅ 不传 session 参数
```

### 3. .env 配置示例

确保 `.env` 文件中正确配置了代理：

```env
# 是否启用代理
USE_PROXY=true

# 代理地址（根据你的代理软件调整）
PROXY_HTTP=http://127.0.0.1:7890
PROXY_HTTPS=http://127.0.0.1:7890
```

常见代理软件默认端口：
- **Clash**: 7890
- **V2Ray**: 10809
- **Shadowsocks**: 1080

### 4. 重启服务

安装完依赖后，重启后端服务：

```bash
cd backend
start.bat
```

## 验证代理是否工作

启动服务后，查看日志输出：

```
INFO:app.core.proxy:代理已启用（通过环境变量）:
INFO:app.core.proxy:  HTTP/HTTPS: http://127.0.0.1:7890
INFO:app.core.proxy:  注意：新版yfinance使用curl_cffi，不再支持传入自定义session
```

下载股票数据时，如果成功会看到：
```
INFO:app.services.stock_export_service:  ✓ AAPL: 252 条记录
INFO:app.services.stock_export_service:下载完成: 成功 1, 失败 0
```

## 常见问题

### Q1: 仍然无法连接 Yahoo Finance

1. 检查代理软件是否正常运行
2. 确认代理端口是否正确
3. 测试代理是否能访问国外网站
4. 查看后端日志中的错误信息

### Q2: curl_cffi 安装失败

尝试以下方法：

```bash
# 使用官方源
pip install curl_cffi

# 或升级 pip 后重试
python -m pip install --upgrade pip
pip install curl_cffi
```

### Q3: 如何测试代理连接

可以在 Python 中运行以下代码测试：

```python
from app.core.proxy import test_proxy_connection, proxy_config
test_proxy_connection(proxy_config)
```

## 技术细节

### curl_cffi 优势

1. **更好的反爬虫能力**：可以模拟真实浏览器的 TLS 指纹
2. **自动处理 Cookie**：更好地处理 Yahoo Finance 的会话管理
3. **环境变量支持**：自动读取系统代理设置

### 代码变更总结

1. **requirements.txt**: 添加 `curl_cffi>=0.5.10`
2. **stock_export_service.py**: 移除 `session` 参数
3. **proxy.py**: 优化环境变量设置，优先设置小写版本
4. **main.py**: 启动时显示代理配置状态
