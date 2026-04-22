# Yahoo Finance 代理配置指南

## 问题背景

自2021年11月起，Yahoo Finance在国内直接访问受限，yfinance库需要通过代理才能正常获取数据。

## 解决方案

### 1. 安装代理软件

推荐使用以下任一代理软件：

- **Clash for Windows**: https://github.com/Fndroid/clash_for_windows_pkg/releases
- **V2RayN**: https://github.com/2dust/v2rayN/releases
- **Shadowsocks**: https://github.com/shadowsocks/shadowsocks-windows/releases

### 2. 配置代理

#### 方式一：修改 .env 文件（推荐）

复制 `.env.example` 为 `.env`：

```bash
cd backend
copy .env.example .env
```

编辑 `.env` 文件：

```env
# 启用代理
USE_PROXY=True

# 根据你的代理软件修改端口
# Clash 默认端口: 7890
PROXY_HTTP=http://127.0.0.1:7890
PROXY_HTTPS=https://127.0.0.1:7890

# V2Ray 默认端口: 10809
# PROXY_HTTP=http://127.0.0.1:10809
# PROXY_HTTPS=https://127.0.0.1:10809

# Shadowsocks 默认端口: 1080
# PROXY_HTTP=http://127.0.0.1:1080
# PROXY_HTTPS=https://127.0.0.1:1080
```

#### 方式二：如果代理需要认证

```env
USE_PROXY=True
PROXY_HTTP=http://username:password@proxy_ip:port
PROXY_HTTPS=https://username:password@proxy_ip:port
```

### 3. 启动代理服务

确保你的代理软件正在运行，并且可以正常访问国外网站。

**测试代理是否正常：**
```bash
# 在浏览器中访问
https://www.google.com

# 或使用命令行
curl -x http://127.0.0.1:7890 https://www.google.com
```

### 4. 测试代理连接

启动后端服务后，访问以下接口测试代理：

```bash
GET http://localhost:8000/api/v1/stocks/proxy/test
```

返回示例：

```json
{
  "code": 200,
  "message": "测试完成",
  "data": {
    "enabled": true,
    "proxy_http": "http://127.0.0.1:7890",
    "proxy_https": "https://127.0.0.1:7890",
    "connection_ok": true
  }
}
```

### 5. 重启后端服务

修改配置后，需要重启后端服务：

```bash
cd D:\python\USstock\backend
.venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

启动时会看到日志：

```
INFO:app.core.proxy:代理已启用:
INFO:app.core.proxy:  HTTP: http://127.0.0.1:7890
INFO:app.core.proxy:  HTTPS: https://127.0.0.1:7890
```

## 常见代理软件配置

### Clash for Windows

1. 下载并安装 Clash
2. 导入订阅链接
3. 选择节点
4. 开启系统代理
5. 默认端口：7890

### V2RayN

1. 下载并安装 V2RayN
2. 添加服务器
3. 设置系统代理
4. 默认端口：10809

### Shadowsocks

1. 下载并安装 Shadowsocks
2. 添加服务器
3. 启用系统代理
4. 默认端口：1080

## 故障排查

### 问题1：连接超时

**症状：**
```
ConnectionTimeout: HTTPSConnectionPool(host='query1.finance.yahoo.com', port=443)
```

**解决：**
1. 检查代理软件是否运行
2. 确认代理端口是否正确
3. 测试代理是否能访问外网

### 问题2：认证失败

**症状：**
```
ProxyError: 407 Proxy Authentication Required
```

**解决：**
1. 检查用户名密码是否正确
2. 确认代理服务器是否需要认证

### 问题3：SSL错误

**症状：**
```
SSLError: certificate verify failed
```

**解决：**
1. 更新证书：`pip install certifi`
2. 或临时禁用验证（不推荐）

## 不使用代理的情况

如果你在海外或可以直连Yahoo Finance，可以不使用代理：

```env
USE_PROXY=False
```

## 注意事项

1. **代理稳定性**：确保代理服务稳定，否则会影响数据下载
2. **流量限制**：注意代理的流量限制
3. **安全性**：不要将包含密码的配置文件上传到公开仓库
4. **性能**：使用代理会增加延迟，批量下载时请耐心等待

## 技术支持

如遇到问题，请检查：

1. 代理软件是否正常运行
2. 端口配置是否正确
3. 网络连接是否正常
4. 查看后端日志中的详细错误信息
