from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select, func
from typing import Optional
from app.models.database import get_session, Stock, StockHistory
from app.schemas.stock import (
    PageRequest, 
    StockResponse, 
    StockListResponse,
    HistoryDataResponse
)
from app.core.redis_client import redis_client
from app.services.stock_service import stock_data_service
import logging

router = APIRouter(prefix="/stocks", tags=["股票管理"])
logger = logging.getLogger(__name__)


@router.get("/list", response_model=StockListResponse)
def get_stock_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    session: Session = Depends(get_session)
):
    """
    获取股票列表（支持分页和搜索）
    """
    try:
        # 构建缓存key
        cache_key = f"stocks:list:{page}:{page_size}:{keyword or ''}"
        
        # 尝试从缓存获取
        cached_data = redis_client.get(cache_key)
        if cached_data:
            logger.info(f"从缓存获取股票列表: {cache_key}")
            return StockListResponse(**cached_data)
        
        # 构建查询
        stmt = select(Stock)
        
        # 关键词搜索
        if keyword:
            stmt = stmt.where(
                (Stock.ticker.contains(keyword.upper())) |
                (Stock.name.contains(keyword))
            )
        
        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = session.exec(count_stmt).one()
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        stocks = session.exec(stmt).all()
        
        # 转换为字典列表
        items = []
        for stock in stocks:
            items.append({
                'id': stock.id,
                'ticker': stock.ticker,
                'name': stock.name,
                'sector': stock.sector,
                'industry': stock.industry,
                'market_cap': stock.market_cap,
                'created_at': stock.created_at.isoformat(),
                'updated_at': stock.updated_at.isoformat()
            })
        
        result = {
            'total': total,
            'page': page,
            'page_size': page_size,
            'items': items
        }
        
        response = StockListResponse(data=result)
        
        # 存入缓存（5分钟过期）
        redis_client.set(cache_key, response.dict(), expire=300)
        
        return response
        
    except Exception as e:
        logger.error(f"获取股票列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}", response_model=StockListResponse)
def get_stock_detail(
    ticker: str,
    session: Session = Depends(get_session)
):
    """
    获取股票详细信息
    """
    try:
        stmt = select(Stock).where(Stock.ticker == ticker.upper())
        stock = session.exec(stmt).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"股票 {ticker} 不存在")
        
        result = {
            'id': stock.id,
            'ticker': stock.ticker,
            'name': stock.name,
            'sector': stock.sector,
            'industry': stock.industry,
            'market_cap': stock.market_cap,
            'created_at': stock.created_at.isoformat(),
            'updated_at': stock.updated_at.isoformat()
        }
        
        return StockListResponse(data=result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取股票详情失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}/history", response_model=HistoryDataResponse)
def get_stock_history(
    ticker: str,
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    limit: int = Query(1000, ge=1, le=5000, description="返回记录数限制"),
    session: Session = Depends(get_session)
):
    """
    获取股票历史数据（K线数据）
    """
    try:
        ticker = ticker.upper()
        
        # 构建缓存key
        cache_key = f"stock:{ticker}:history:{start_date}:{end_date}:{limit}"
        
        # 尝试从缓存获取
        cached_data = redis_client.get(cache_key)
        if cached_data:
            logger.info(f"从缓存获取历史数据: {cache_key}")
            return HistoryDataResponse(**cached_data)
        
        # 构建查询
        stmt = select(StockHistory).where(StockHistory.ticker == ticker)
        
        # 日期范围过滤
        if start_date:
            stmt = stmt.where(StockHistory.date >= start_date)
        if end_date:
            stmt = stmt.where(StockHistory.date <= end_date)
        
        # 按日期排序，最新的在前
        stmt = stmt.order_by(StockHistory.date.desc())
        stmt = stmt.limit(limit)
        
        histories = session.exec(stmt).all()
        
        if not histories:
            raise HTTPException(status_code=404, detail=f"股票 {ticker} 没有历史数据")
        
        # 反转列表，使日期从旧到新
        histories = list(reversed(histories))
        
        # 转换为字典列表
        items = []
        for h in histories:
            items.append({
                'id': h.id,
                'date': h.date,
                'open': h.open,
                'high': h.high,
                'low': h.low,
                'close': h.close,
                'volume': h.volume,
                'dividends': h.dividends,
                'stock_splits': h.stock_splits
            })
        
        result = {
            'ticker': ticker,
            'count': len(items),
            'data': items
        }
        
        response = HistoryDataResponse(data=result)
        
        # 存入缓存（1小时过期）
        redis_client.set(cache_key, response.dict(), expire=3600)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取历史数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch", response_model=StockListResponse)
def fetch_stock_data(
    tickers: Optional[list] = Query(None, description="股票代码列表"),
    period: str = Query("10y", description="时间周期"),
    session: Session = Depends(get_session)
):
    """
    手动触发数据抓取
    """
    try:
        # 如果没有提供股票代码，使用默认列表
        if not tickers:
            tickers = stock_data_service.get_default_tickers()
        
        # 执行批量抓取
        result = stock_data_service.fetch_and_save_stocks(session, tickers, period)
        
        return StockListResponse(
            message="数据抓取完成",
            data=result
        )
        
    except Exception as e:
        logger.error(f"数据抓取失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/suggest", response_model=StockListResponse)
def search_suggestions(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
    session: Session = Depends(get_session)
):
    """
    股票搜索建议
    """
    try:
        q_upper = q.upper()
        
        stmt = select(Stock).where(
            Stock.ticker.contains(q_upper)
        ).limit(limit)
        
        stocks = session.exec(stmt).all()
        
        items = [
            {
                'ticker': stock.ticker,
                'name': stock.name
            }
            for stock in stocks
        ]
        
        return StockListResponse(data={'suggestions': items})
        
    except Exception as e:
        logger.error(f"搜索建议失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fetch-10year", response_model=dict)
def fetch_10year_data(
    session: Session = Depends(get_session)
):
    """
    手动触发10年历史数据抓取（管理员功能）
    """
    try:
        from app.tasks.scheduler import fetch_10year_history_job
        
        # 在后台线程中执行，避免阻塞
        import threading
        thread = threading.Thread(target=fetch_10year_history_job)
        thread.daemon = True
        thread.start()
        
        return {
            'code': 200,
            'message': '10年数据抓取任务已启动，请在日志中查看进度',
            'data': {'status': 'started'}
        }
        
    except Exception as e:
        logger.error(f"启动10年数据抓取任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
