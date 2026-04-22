from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.models.database import init_db
from app.routers import stocks, users, stock_download
from app.tasks.scheduler import start_scheduler, stop_scheduler
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("正在启动应用...")
    
    # 初始化代理配置（导入即自动配置）
    from app.core import proxy
    if settings.USE_PROXY:
        logger.info(f"代理已启用: {settings.PROXY_HTTP}")
    else:
        logger.info("代理未启用")
    
    # 初始化数据库
    init_db()
    logger.info("数据库初始化完成")
    
    # 启动定时任务
    start_scheduler()
    logger.info("定时任务调度器已启动")
    
    yield
    
    # 关闭时执行
    logger.info("正在关闭应用...")
    stop_scheduler()
    logger.info("应用已关闭")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="股票数据分析系统API",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(stocks.router, prefix=settings.API_PREFIX)
app.include_router(users.router, prefix=settings.API_PREFIX)  # 认证路由
app.include_router(users.user_router, prefix=settings.API_PREFIX)  # 用户管理路由
app.include_router(stock_download.router, prefix=settings.API_PREFIX)  # 股票数据下载路由


@app.get("/")
def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
