from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用配置
    APP_NAME: str = "Stock Analysis System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/stock_db?charset=utf8mb4"
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    
    # API配置
    API_PREFIX: str = "/api/v1"
    
    # 数据抓取配置
    DEFAULT_PERIOD: str = "10y"
    BATCH_SIZE: int = 5
    REQUEST_DELAY: int = 3
    MAX_RETRIES: int = 3
    
    # 代理配置（用于访问Yahoo Finance）
    USE_PROXY: bool =  True  # 是否启用代理
    PROXY_HTTP: str = "http://127.0.0.1:10809"  # HTTP代理地址
    PROXY_HTTPS: str = "https://127.0.0.1:10809"  # HTTPS代理地址
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
