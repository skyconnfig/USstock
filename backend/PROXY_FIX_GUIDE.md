# Proxy Connection Fix Guide

## Problem Analysis

From your test output, I can see:

1. ✓ curl_cffi is installed
2. ✗ `packaging` module missing (needed for version checking)
3. ✗ Environment variables NOT set (HTTP_PROXY shows "未设置")
4. ✗ Proxy connection failed: `Connection was reset`
5. ✗ Stock download failed

**Root Cause**: Your proxy at port 10808 is not responding or not running.

---

## Quick Fix Steps

### Step 1: Install Missing Dependencies

Double-click to run:
```
install_deps.bat
```

Or manually:
```bash
cd backend
venv\Scripts\activate
pip install packaging>=23.0
```

### Step 2: Find Your Correct Proxy Port

**Run the diagnostic tool:**
```bash
diagnose_proxy.bat
```

This will:
- Scan common proxy ports (7890, 10809, 1080, etc.)
- Test which ports are open
- Test which proxies actually work
- Give you the correct configuration

### Step 3: Update .env File

Based on the diagnostic results, update your `.env` file:

```env
USE_PROXY=True
PROXY_HTTP=http://127.0.0.1:CORRECT_PORT
PROXY_HTTPS=http://127.0.0.1:CORRECT_PORT
```

**Common proxy ports:**
- Clash / Clash Verge: **7890**
- V2Ray / V2RayN: **10809**
- Shadowsocks / SSR: **1080**
- NekoBox / Sing-box: **20170**

**Important**: Use `http://` for BOTH HTTP and HTTPS (not `https://`)

### Step 4: Verify Proxy is Running

Make sure your proxy software is:
1. ✓ Started/Running
2. ✓ Not paused
3. ✓ System proxy mode enabled (optional, but helpful)

Check your proxy software's status page for the correct port.

### Step 5: Test Again

```bash
test_proxy.bat
```

All tests should pass now.

---

## Common Issues & Solutions

### Issue 1: "Connection was reset"

**Cause**: Proxy software not running or wrong port

**Solution**:
1. Open your proxy software (Clash/V2Ray/etc.)
2. Check what port it's using
3. Make sure it's started (not paused)
4. Run `diagnose_proxy.bat` to find the correct port

### Issue 2: Environment Variables Not Set

**Cause**: proxy.py not imported before checking

**Solution**: Already fixed in test_proxy.py - it now forces environment variable setup

### Issue 3: "No module named 'packaging'"

**Solution**:
```bash
pip install packaging>=23.0
```

### Issue 4: Direct Connection Works

If you're NOT in China or a restricted region, you might not need a proxy:

```env
USE_PROXY=False
```

Test with:
```python
python -c "import yfinance as yf; print(yf.download('AAPL', period='1d'))"
```

---

## Diagnostic Commands

### Check if proxy port is listening:
```bash
netstat -ano | findstr "10808"
netstat -ano | findstr "7890"
netstat -ano | findstr "10809"
```

### Test proxy with curl:
```bash
curl -x http://127.0.0.1:7890 https://www.google.com
```

### Check environment variables:
```bash
echo %HTTP_PROXY%
echo %HTTPS_PROXY%
```

---

## Example Configurations

### For Clash Users:
```env
USE_PROXY=True
PROXY_HTTP=http://127.0.0.1:7890
PROXY_HTTPS=http://127.0.0.1:7890
```

### For V2Ray Users:
```env
USE_PROXY=True
PROXY_HTTP=http://127.0.0.1:10809
PROXY_HTTPS=http://127.0.0.1:10809
```

### For Shadowsocks Users:
```env
USE_PROXY=True
PROXY_HTTP=http://127.0.0.1:1080
PROXY_HTTPS=http://127.0.0.1:1080
```

### No Proxy Needed:
```env
USE_PROXY=False
```

---

## Verification Checklist

After fixing, verify:

- [ ] `packaging` module installed
- [ ] Proxy software is running
- [ ] Correct port identified (use diagnose_proxy.bat)
- [ ] .env file updated with correct port
- [ ] Both PROXY_HTTP and PROXY_HTTPS use `http://` protocol
- [ ] test_proxy.bat shows all tests passing
- [ ] Can download stock data in the web interface

---

## Need More Help?

Run this and share the output:
```bash
diagnose_proxy.bat > diagnosis.txt
```

Send `diagnosis.txt` for further assistance.
