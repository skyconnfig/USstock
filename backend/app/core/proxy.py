"""
网络代理工具
用于配置yfinance的代理访问
"""
import os
import yfinance as yf
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def configure_proxy():
    """
    配置yfinance代理
    
    支持的代理类型：
    - HTTP代理: http://user:pass@proxy_ip:port
    - HTTPS代理: https://user:pass@proxy_ip:port
    - SOCKS5代理: socks5://user:pass@proxy_ip:port
    
    常见代理软件默认端口：
    - Clash: 7890
    - V2Ray: 10809
    - Shadowsocks: 1080
    """
    if not settings.USE_PROXY:
        logger.info("代理未启用，使用直连模式")
        return None
    
    # 新版yfinance使用curl_cffi，需要设置环境变量
    # curl_cffi会自动读取这些环境变量
    os.environ['HTTP_PROXY'] = settings.PROXY_HTTP
    os.environ['HTTPS_PROXY'] = settings.PROXY_HTTPS
    os.environ['http_proxy'] = settings.PROXY_HTTP
    os.environ['https_proxy'] = settings.PROXY_HTTPS
    
    logger.info(f"代理已启用（通过环境变量）:")
    logger.info(f"  HTTP/HTTPS: {settings.PROXY_HTTP}")
    logger.info(f"  注意：新版yfinance使用curl_cffi，不再支持传入自定义session")
    
    return {
        'http': settings.PROXY_HTTP,
        'https': settings.PROXY_HTTPS
    }


def get_yfinance_session(proxy_config: dict = None):
    """
    获取配置了代理的yfinance session
    
    Args:
        proxy_config: 代理配置字典 {'http': '...', 'https': '...'}
        
    Returns:
        配置好的session对象
    """
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    import urllib3
    
    # 禁用SSL警告（代理环境下可能需要）
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # 创建session
    session = requests.Session()
    
    # 配置重试策略
    retry_strategy = Retry(
        total=3,  # 最大重试次数
        backoff_factor=1,  # 重试间隔因子
        status_forcelist=[429, 500, 502, 503, 504],  # 需要重试的状态码
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    # 配置代理
    if proxy_config:
        session.proxies.update(proxy_config)
        logger.info("Session已配置代理")
    
    # 设置请求头
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
    })
    
    # 注意：不要禁用SSL验证，这会导致安全问题
    # session.verify = False
    
    return session


def test_proxy_connection(proxy_config: dict = None):
    """
    测试代理连接是否正常
    
    Args:
        proxy_config: 代理配置字典
        
    Returns:
        bool: 连接是否成功
    """
    try:
        # 使用curl_cffi测试（与yfinance保持一致）
        try:
            from curl_cffi import requests as curl_requests
            use_curl = True
            logger.info("使用 curl_cffi 进行代理测试")
        except ImportError:
            import requests as curl_requests
            use_curl = False
            logger.info("使用 requests 进行代理测试")
        
        test_url = "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?interval=1d&range=1d"
        
        if use_curl:
            # curl_cffi 会自动读取环境变量中的代理设置
            response = curl_requests.get(test_url, timeout=10, impersonate="chrome120")
        else:
            if proxy_config:
                response = curl_requests.get(test_url, proxies=proxy_config, timeout=10)
            else:
                response = curl_requests.get(test_url, timeout=10)
        
        if response.status_code == 200:
            logger.info("✓ 代理连接测试成功")
            return True
        else:
            logger.warning(f"⚠ 代理连接测试返回状态码: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"✗ 代理连接测试失败: {str(e)}")
        return False


# 全局代理配置
proxy_config = None

# 初始化时配置代理
if settings.USE_PROXY:
    proxy_config = configure_proxy()
