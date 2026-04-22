from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== 股票相关Schema ====================

class StockBase(BaseModel):
    """股票基础信息"""
    ticker: str = Field(..., description="股票代码")
    name: Optional[str] = Field(None, description="股票名称")
    sector: Optional[str] = Field(None, description="行业板块")
    industry: Optional[str] = Field(None, description="行业")
    market_cap: Optional[float] = Field(None, description="市值")


class StockCreate(StockBase):
    """创建股票"""
    pass


class StockUpdate(BaseModel):
    """更新股票"""
    name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None


class StockResponse(StockBase):
    """股票响应"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== 历史数据相关Schema ====================

class StockHistoryBase(BaseModel):
    """历史数据基础"""
    ticker: str
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    dividends: float = 0
    stock_splits: float = 0


class StockHistoryResponse(StockHistoryBase):
    """历史数据响应"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== 分页相关Schema ====================

class PageRequest(BaseModel):
    """分页请求"""
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")
    keyword: Optional[str] = Field(None, description="搜索关键词")


class PageResponse(BaseModel):
    """分页响应"""
    total: int
    page: int
    page_size: int
    items: list


# ==================== 通用响应Schema ====================

class ResponseModel(BaseModel):
    """通用响应模型"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="消息")
    data: Optional[dict] = Field(None, description="数据")


class StockListResponse(BaseModel):
    """股票列表响应"""
    code: int = 200
    message: str = "success"
    data: dict


class HistoryDataResponse(BaseModel):
    """历史数据响应"""
    code: int = 200
    message: str = "success"
    data: dict
