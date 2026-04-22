"""
代理配置测试脚本
用于验证 curl_cffi 是否正确安装和配置
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_curl_cffi():
    """测试 curl_cffi 是否安装"""
    print("=" * 50)
    print("测试 1: 检查 curl_cffi 安装")
    print("=" * 50)
    
    try:
        from curl_cffi import requests
        print("✓ curl_cffi 已安装")
        print(f"  版本: {requests.__version__ if hasattr(requests, '__version__') else '未知'}")
        return True
    except ImportError as e:
        print(f"✗ curl_cffi 未安装: {e}")
        print("\n请运行以下命令安装:")
        print("  pip install curl_cffi>=0.5.10")
        return False


def test_yfinance():
    """测试 yfinance 版本"""
    print("\n" + "=" * 50)
    print("测试 2: 检查 yfinance 版本")
    print("=" * 50)
    
    try:
        import yfinance as yf
        version = yf.__version__ if hasattr(yf, '__version__') else '未知'
        print(f"✓ yfinance 已安装，版本: {version}")
        
        # 检查版本是否 >= 0.2.33
        from packaging import version as pkg_version
        if pkg_version.parse(version) >= pkg_version.parse("0.2.33"):
            print("  ✓ 版本支持 curl_cffi")
        else:
            print("  ⚠ 建议升级到 0.2.33 或更高版本")
        
        return True
    except ImportError as e:
        print(f"✗ yfinance 未安装: {e}")
        return False


def test_proxy_config():
    """测试代理配置"""
    print("\n" + "=" * 50)
    print("测试 3: 检查代理配置")
    print("=" * 50)
    
    try:
        from app.core.config import settings
        from app.core import proxy  # 导入以触发代理初始化
        
        if settings.USE_PROXY:
            print(f"✓ 代理已启用")
            print(f"  HTTP: {settings.PROXY_HTTP}")
            print(f"  HTTPS: {settings.PROXY_HTTPS}")
            
            # 强制重新设置环境变量（确保生效）
            import os
            os.environ['HTTP_PROXY'] = settings.PROXY_HTTP
            os.environ['HTTPS_PROXY'] = settings.PROXY_HTTPS
            os.environ['http_proxy'] = settings.PROXY_HTTP
            os.environ['https_proxy'] = settings.PROXY_HTTPS
            
            # 检查环境变量
            http_proxy = os.environ.get('HTTP_PROXY', '未设置')
            https_proxy = os.environ.get('HTTPS_PROXY', '未设置')
            print(f"\n  环境变量:")
            print(f"    HTTP_PROXY: {http_proxy}")
            print(f"    HTTPS_PROXY: {https_proxy}")
        else:
            print("⚠ 代理未启用（如果在国内可能需要配置）")
        
        return True
    except Exception as e:
        print(f"✗ 配置检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_proxy_connection():
    """测试代理连接"""
    print("\n" + "=" * 50)
    print("测试 4: 测试代理连接")
    print("=" * 50)
    
    try:
        from app.core.proxy import test_proxy_connection, proxy_config
        
        print("正在测试连接到 Yahoo Finance...")
        result = test_proxy_connection(proxy_config)
        
        if result:
            print("✓ 代理连接测试成功")
        else:
            print("✗ 代理连接测试失败")
            print("\n可能的原因:")
            print("  1. 代理软件未启动")
            print("  2. 代理端口配置错误")
            print("  3. 网络连接问题")
        
        return result
    except Exception as e:
        print(f"✗ 测试过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_stock_download():
    """测试下载单只股票"""
    print("\n" + "=" * 50)
    print("测试 5: 测试下载股票数据 (AAPL)")
    print("=" * 50)
    
    try:
        import yfinance as yf
        
        print("正在下载 AAPL 最近1天的数据...")
        data = yf.download(
            tickers='AAPL',
            period='1d',
            interval='1d',
            progress=False
        )
        
        if data is not None and not data.empty:
            print(f"✓ 下载成功，共 {len(data)} 条记录")
            print(f"\n数据预览:")
            print(data.tail())
            return True
        else:
            print("✗ 下载失败：返回数据为空")
            return False
            
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 50)
    print("Yahoo Finance 代理配置测试")
    print("=" * 50 + "\n")
    
    results = []
    
    # 运行测试
    results.append(("curl_cffi 安装", test_curl_cffi()))
    results.append(("yfinance 版本", test_yfinance()))
    results.append(("代理配置", test_proxy_config()))
    results.append(("代理连接", test_proxy_connection()))
    results.append(("股票下载", test_stock_download()))
    
    # 打印总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！代理配置正确。")
    else:
        print("\n⚠ 部分测试失败，请检查上述错误信息。")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
