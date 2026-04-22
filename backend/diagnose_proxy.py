"""
Proxy Diagnostic Tool - Help find working proxy configuration
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_proxy_software():
    """Check common proxy software ports"""
    print("=" * 60)
    print("Step 1: Checking Common Proxy Software")
    print("=" * 60)
    
    common_ports = {
        'Clash': 7890,
        'Clash Verge': 7890,
        'V2Ray': 10809,
        'V2RayN': 10809,
        'Shadowsocks': 1080,
        'ShadowsocksR': 1080,
        'NekoBox': 20170,
        'Sing-box': 20170,
    }
    
    import socket
    
    working_proxies = []
    
    for name, port in common_ports.items():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            
            if result == 0:
                print(f"✓ Port {port} is OPEN - {name} might be running")
                working_proxies.append((name, port))
            else:
                print(f"✗ Port {port} is CLOSED - {name}")
        except Exception as e:
            print(f"? Port {port} check failed: {e}")
    
    print()
    if working_proxies:
        print(f"Found {len(working_proxies)} potential proxy(ies):")
        for name, port in working_proxies:
            print(f"  - {name}: http://127.0.0.1:{port}")
    else:
        print("⚠ No common proxy software detected!")
        print("Please make sure your proxy software is running.")
    
    return working_proxies


def test_proxy_connection(proxy_url, timeout=5):
    """Test if a proxy URL works"""
    try:
        from curl_cffi import requests
        
        # Test with Yahoo Finance
        test_url = "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?interval=1d&range=1d"
        
        proxies = {
            'http': proxy_url,
            'https': proxy_url
        }
        
        response = requests.get(
            test_url, 
            proxies=proxies, 
            timeout=timeout,
            impersonate="chrome120"
        )
        
        if response.status_code == 200:
            return True, "Success"
        else:
            return False, f"Status code: {response.status_code}"
            
    except Exception as e:
        error_msg = str(e)
        if "Connection was reset" in error_msg or "Recv failure" in error_msg:
            return False, "Connection reset (proxy not responding)"
        elif "timed out" in error_msg.lower():
            return False, "Connection timed out"
        elif "refused" in error_msg.lower():
            return False, "Connection refused"
        else:
            return False, error_msg


def test_proxy_ports(ports):
    """Test multiple proxy ports"""
    print("\n" + "=" * 60)
    print("Step 2: Testing Proxy Connections")
    print("=" * 60)
    
    working_configs = []
    
    for name, port in ports:
        # Test both http and https protocols
        for protocol in ['http']:  # Most proxies use http:// for both
            proxy_url = f"{protocol}://127.0.0.1:{port}"
            print(f"\nTesting: {proxy_url}")
            
            success, message = test_proxy_connection(proxy_url)
            
            if success:
                print(f"  ✓ WORKS! {message}")
                working_configs.append(proxy_url)
            else:
                print(f"  ✗ Failed: {message}")
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    if working_configs:
        print(f"\n✓ Found {len(working_configs)} working proxy configuration(s):\n")
        for i, config in enumerate(working_configs, 1):
            print(f"{i}. {config}")
        
        print("\n" + "=" * 60)
        print("Recommended .env Configuration:")
        print("=" * 60)
        best_config = working_configs[0]
        print(f"\nUSE_PROXY=True")
        print(f"PROXY_HTTP={best_config}")
        print(f"PROXY_HTTPS={best_config}")
        
        return working_configs
    else:
        print("\n✗ No working proxy configuration found!\n")
        print("Possible solutions:")
        print("1. Make sure your proxy software is running")
        print("2. Check the correct port in your proxy software settings")
        print("3. If proxy requires authentication, use format:")
        print("   http://username:password@127.0.0.1:port")
        print("4. Try disabling firewall temporarily to test")
        return []


def test_direct_connection():
    """Test direct connection without proxy"""
    print("\n" + "=" * 60)
    print("Step 3: Testing Direct Connection (No Proxy)")
    print("=" * 60)
    
    try:
        from curl_cffi import requests
        
        test_url = "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?interval=1d&range=1d"
        
        print("Attempting direct connection to Yahoo Finance...")
        response = requests.get(test_url, timeout=5, impersonate="chrome120")
        
        if response.status_code == 200:
            print("✓ Direct connection WORKS! You may not need a proxy.")
            print("\nRecommended .env Configuration:")
            print("USE_PROXY=False")
            return True
        else:
            print(f"✗ Direct connection failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Direct connection failed: {e}")
        print("\nThis is expected if you're in a region with restricted access.")
        print("You will need a working proxy to access Yahoo Finance.")
        return False


def main():
    """Run diagnostic"""
    print("\n" + "=" * 60)
    print("Yahoo Finance Proxy Diagnostic Tool")
    print("=" * 60)
    print()
    print("This tool will help you find the correct proxy configuration.")
    print()
    
    # Step 1: Check for running proxy software
    working_ports = check_proxy_software()
    
    if not working_ports:
        print("\n⚠ No proxy software detected on common ports.")
        choice = input("\nDo you want to continue testing anyway? (y/n): ").lower()
        if choice != 'y':
            print("\nPlease start your proxy software and run this script again.")
            sys.exit(1)
        
        # Ask user for port
        try:
            port = int(input("\nEnter your proxy port number: "))
            working_ports = [('Custom', port)]
        except:
            print("Invalid port number.")
            sys.exit(1)
    
    # Step 2: Test proxy connections
    working_configs = test_proxy_ports(working_ports)
    
    # Step 3: Test direct connection
    if not working_configs:
        direct_works = test_direct_connection()
        
        if not direct_works:
            print("\n" + "=" * 60)
            print("FINAL RECOMMENDATION")
            print("=" * 60)
            print("\n1. Start your proxy software (Clash/V2Ray/Shadowsocks)")
            print("2. Note the proxy port from the software settings")
            print("3. Update .env file with correct port:")
            print("   USE_PROXY=True")
            print("   PROXY_HTTP=http://127.0.0.1:YOUR_PORT")
            print("   PROXY_HTTPS=http://127.0.0.1:YOUR_PORT")
            print("4. Run this diagnostic tool again")
    
    print("\n" + "=" * 60)
    print("Diagnostic Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
