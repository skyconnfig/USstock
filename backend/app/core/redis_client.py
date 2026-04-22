import json
from typing import Optional, Any
from app.core.config import settings

# 全局变量：Redis是否可用
REDIS_AVAILABLE = False
redis_module = None

try:
    import redis as redis_module_temp
    redis_module = redis_module_temp
    REDIS_AVAILABLE = True
except ImportError:
    print("警告: Redis库未安装，缓存功能将被禁用")


class RedisClient:
    """Redis客户端封装"""
    
    def __init__(self):
        self.client = None
        
        if REDIS_AVAILABLE and redis_module:
            try:
                self.client = redis_module.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    db=settings.REDIS_DB,
                    password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )
                # 测试连接
                self.client.ping()
                print("✓ Redis连接成功")
            except Exception as e:
                print(f"⚠ Redis连接失败: {e}，缓存功能将被禁用")
                self.client = None
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if not self.client:
            return None
        try:
            value = self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            print(f"Redis GET error: {e}")
            return None
    
    def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """设置缓存"""
        if not self.client:
            return False
        try:
            serialized = json.dumps(value, ensure_ascii=False, default=str)
            return self.client.setex(key, expire, serialized)
        except Exception as e:
            print(f"Redis SET error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存"""
        if not self.client:
            return False
        try:
            return self.client.delete(key) > 0
        except Exception as e:
            print(f"Redis DELETE error: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """检查key是否存在"""
        if not self.client:
            return False
        try:
            return self.client.exists(key) > 0
        except Exception as e:
            print(f"Redis EXISTS error: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> bool:
        """清除匹配模式的缓存"""
        if not self.client:
            return True
        try:
            keys = self.client.keys(pattern)
            if keys:
                return self.client.delete(*keys) > 0
            return True
        except Exception as e:
            print(f"Redis CLEAR error: {e}")
            return False


# 全局Redis实例
redis_client = RedisClient()
