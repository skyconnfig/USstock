from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional
from datetime import datetime
from app.core.config import settings


# 数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)


def get_session():
    """获取数据库会话"""
    with Session(engine) as session:
        yield session


def init_db():
    """初始化数据库"""
    SQLModel.metadata.create_all(engine)


# ==================== 数据模型 ====================

class Stock(SQLModel, table=True):
    """股票基本信息表"""
    __tablename__ = "stocks"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    ticker: str = Field(unique=True, index=True, description="股票代码")
    name: Optional[str] = Field(default=None, description="股票名称")
    sector: Optional[str] = Field(default=None, description="行业板块")
    industry: Optional[str] = Field(default=None, description="行业")
    market_cap: Optional[float] = Field(default=None, description="市值")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")


class StockHistory(SQLModel, table=True):
    """股票历史数据表"""
    __tablename__ = "stock_history"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    ticker: str = Field(index=True, description="股票代码")
    date: str = Field(index=True, description="交易日期")
    open: float = Field(description="开盘价")
    high: float = Field(description="最高价")
    low: float = Field(description="最低价")
    close: float = Field(description="收盘价")
    volume: int = Field(description="成交量")
    dividends: float = Field(default=0, description="股息")
    stock_splits: float = Field(default=0, description="股票拆分")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    
    class Config:
        unique_together = [("ticker", "date")]


class DataFetchLog(SQLModel, table=True):
    """数据抓取日志表"""
    __tablename__ = "data_fetch_logs"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    ticker: str = Field(index=True, description="股票代码")
    status: str = Field(description="状态: success/failed")
    message: Optional[str] = Field(default=None, description="消息")
    records_count: int = Field(default=0, description="记录数")
    fetch_time: datetime = Field(default_factory=datetime.utcnow, description="抓取时间")


class User(SQLModel, table=True):
    """用户表"""
    __tablename__ = "users"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, max_length=50, description="用户名")
    email: str = Field(unique=True, index=True, max_length=100, description="邮箱")
    password_hash: str = Field(max_length=255, description="密码哈希")
    full_name: Optional[str] = Field(default=None, max_length=100, description="姓名")
    role: str = Field(default="user", max_length=20, description="角色: admin/user")
    is_active: bool = Field(default=True, description="是否激活")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新时间")
