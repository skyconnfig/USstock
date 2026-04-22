# 修复说明：Yahoo Finance 代理配置优化

## 问题根源

新版 yfinance (>=0.2.33) 不再支持传入自定义的 `requests.Session` 对象，而是使用 `curl_cffi` 库来处理网络请求。之前的代码尝试传入自定义 session 导致以下错误：

```
WARNING: Yahoo API requires curl_cffi session not <class 'requests.sessions.Session'>. 
Solution: stop setting session, let YF handle.
ERROR: 没有成功下载任何股票数据
```

## 解决方案

### 核心改动

1. **移除 session 参数传递**
   - 文件: `app/services/stock_export_service.py`
   - 变更: `yf.download()` 不再传入 `session` 参数
   - 原因: yfinance 内部会自动使用 curl_cffi

2. **添加 curl_cffi 依赖**
   - 文件: `requirements.txt`
   - 新增: `curl_cffi>=0.5.10`

3. **优化代理配置方式**
   - 文件: `app/core/proxy.py`
   - 变更: 通过环境变量配置代理（同时设置大写和小写版本）
   - 说明: curl_cffi 会自动读取 `HTTP_PROXY` 和 `HTTPS_PROXY` 环境变量

4. **增强错误处理**
   - 文件: `app/services/stock_export_service.py`
   - 新增: 检测 curl_cffi/session 相关错误并给出明确提示
   - 新增: 区分限流错误和代理连接错误

5. **启动时显示代理状态**
   - 文件: `app/main.py`
   - 新增: 应用启动时打印代理配置信息

## 安装步骤

### 方法 1: 使用快速安装脚本（推荐）

```bash
cd backend
install_curl_cffi.bat
```

### 方法 2: 手动安装

```bash
cd backend
venv\Scripts\activate
pip install curl_cffi>=0.5.10
```

### 方法 3: 重新安装所有依赖

```bash
cd backend
install.bat
```

## 验证修复

### 运行测试脚本

```bash
cd backend
test_proxy.bat
```

测试脚本会检查：
1. ✓ curl_cffi 是否正确安装
2. ✓ yfinance 版本是否兼容
3. ✓ 代理配置是否正确
4. ✓ 代理连接是否正常
5. ✓ 能否成功下载股票数据

### 查看日志输出

启动后端服务后，应该看到：

```
INFO:app.core.proxy:代理已启用（通过环境变量）:
INFO:app.core.proxy:  HTTP/HTTPS: http://127.0.0.1:7890
INFO:app.core.proxy:  注意：新版yfinance使用curl_cffi，不再支持传入自定义session
```

下载股票数据时：

```
INFO:app.services.stock_export_service:开始下载 1 只股票的数据: 2023-01-01 到 2024-01-01
INFO:app.services.stock_export_service:使用代理: {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}
INFO:app.services.stock_export_service:处理批次 [1/1]: AAPL
INFO:app.services.stock_export_service:  尝试 1/3...
INFO:app.services.stock_export_service:  ✓ AAPL: 252 条记录
INFO:app.services.stock_export_service:下载完成: 成功 1, 失败 0
```

## 配置文件检查

确保 `.env` 文件中正确配置了代理：

```env
# 启用代理
USE_PROXY=True

# 代理地址（根据你的代理软件调整端口）
PROXY_HTTP=http://127.0.0.1:7890
PROXY_HTTPS=http://127.0.0.1:7890
```

常见代理软件默认端口：
- **Clash**: 7890
- **V2Ray**: 10809  
- **Shadowsocks**: 1080

## 常见问题排查

### Q1: 仍然报错 "curl_cffi session"

**原因**: curl_cffi 未正确安装

**解决**:
```bash
pip uninstall curl_cffi
pip install curl_cffi>=0.5.10
```

### Q2: 代理连接失败

**检查清单**:
1. 代理软件是否正在运行？
2. 代理端口是否正确？
3. 防火墙是否阻止了连接？
4. 代理是否需要用户名密码认证？

**测试代理**:
```python
python test_proxy.py
```

### Q3: 下载速度慢或超时

**优化建议**:
1. 更换更快的代理节点
2. 增加重试次数（修改 `stock_export_service.py` 中的 `max_retries`）
3. 增加批次间隔时间（修改 `min_delay` 和 `max_delay`）

### Q4: 某些股票下载失败

**可能原因**:
- 股票代码不存在或已退市
- Yahoo Finance 该股票数据不完整
- 临时网络问题

**解决**: 查看日志中的具体错误信息，失败的股票会在下次重试

## 技术细节

### curl_cffi 的优势

1. **更好的反爬虫能力**: 可以模拟真实浏览器的 TLS 指纹
2. **自动 Cookie 管理**: 更好地处理 Yahoo Finance 的会话
3. **环境变量支持**: 自动读取系统代理设置
4. **更高的兼容性**: 与新版 yfinance 完全兼容

### 为什么不再使用自定义 Session

- yfinance 从 0.2.33 版本开始内部使用 curl_cffi
- curl_cffi 需要特殊的 session 类型（`curl_cffi.requests.Session`）
- 传入普通的 `requests.Session` 会导致类型不匹配错误
- 最佳实践是让 yfinance 自己管理 session

### 环境变量优先级

curl_cffi 读取环境变量的顺序：
1. `http_proxy` / `https_proxy` (小写，Unix 风格)
2. `HTTP_PROXY` / `HTTPS_PROXY` (大写，Windows 风格)

我们的代码同时设置了两种格式以确保兼容性。

## 文件变更清单

| 文件 | 变更类型 | 说明 |
|------|---------|------|
| `requirements.txt` | 新增依赖 | 添加 curl_cffi>=0.5.10 |
| `app/services/stock_export_service.py` | 修改 | 移除 session 参数，增强错误处理 |
| `app/core/proxy.py` | 优化 | 改进环境变量设置，更新测试函数 |
| `app/main.py` | 新增 | 启动时显示代理配置状态 |
| `.env.example` | 更新 | 修改默认值为 True，统一协议 |
| `install_curl_cffi.bat` | 新增 | 快速安装脚本 |
| `test_proxy.py` | 新增 | 代理配置测试脚本 |
| `test_proxy.bat` | 新增 | 测试脚本启动器 |
| `PROXY_FIX.md` | 新增 | 详细修复说明文档 |

## 后续维护建议

1. **定期检查 yfinance 版本**: 保持使用最新版本以获得更好的稳定性
2. **监控代理性能**: 如果频繁失败，考虑更换代理服务
3. **关注速率限制**: Yahoo Finance 有请求频率限制，保持适当的延迟
4. **备份配置**: 保存好 `.env` 文件，不要提交到版本控制

## 联系支持

如果问题仍未解决，请提供：
1. 完整的错误日志
2. `test_proxy.py` 的运行结果
3. `.env` 配置（隐藏敏感信息）
4. 代理软件类型和版本
