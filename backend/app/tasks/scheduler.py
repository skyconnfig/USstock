from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlmodel import Session
from app.models.database import engine, init_db
from app.services.stock_service import stock_data_service
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_all_stocks_job():
    """定时任务：抓取所有股票数据（每日增量更新）"""
    logger.info("开始执行定时数据抓取任务（每日增量更新）...")
    
    try:
        with Session(engine) as session:
            # 获取默认股票列表
            tickers = stock_data_service.get_default_tickers()
            
            # 执行批量抓取（使用1y周期进行每日更新）
            result = stock_data_service.fetch_and_save_stocks(session, tickers, period='1y')
            
            logger.info(f"定时任务完成: {result}")
            
    except Exception as e:
        logger.error(f"定时任务执行失败: {str(e)}", exc_info=True)


def fetch_10year_history_job():
    """定时任务：抓取10年历史数据（每周执行）"""
    logger.info("开始执行10年历史数据抓取任务...")
    
    try:
        with Session(engine) as session:
            # 获取默认股票列表
            tickers = stock_data_service.get_default_tickers()
            
            # 执行批量抓取（使用10y周期）
            result = stock_data_service.fetch_and_save_stocks(session, tickers, period='10y')
            
            logger.info(f"10年历史数据抓取完成: {result}")
            
    except Exception as e:
        logger.error(f"10年历史数据抓取任务失败: {str(e)}", exc_info=True)


def init_scheduler():
    """初始化定时任务调度器"""
    scheduler = BackgroundScheduler()
    
    # 每天凌晨2点执行数据更新（增量更新，1年数据）
    scheduler.add_job(
        func=fetch_all_stocks_job,
        trigger=CronTrigger(hour=2, minute=0),
        id='fetch_stocks_daily',
        name='每日股票数据更新（1年）',
        replace_existing=True,
        max_instances=1
    )
    
    # 每周日凌晨3点执行10年历史数据抓取
    scheduler.add_job(
        func=fetch_10year_history_job,
        trigger=CronTrigger(day_of_week='sun', hour=3, minute=0),
        id='fetch_10year_history_weekly',
        name='每周10年历史数据更新',
        replace_existing=True,
        max_instances=1
    )
    
    # 启动调度器
    scheduler.start()
    logger.info("定时任务调度器已启动")
    logger.info("任务列表:")
    logger.info("  - 每日股票数据更新: 每天凌晨 02:00 (1年数据)")
    logger.info("  - 10年历史数据更新: 每周日凌晨 03:00")
    
    return scheduler


# 全局调度器实例
scheduler = None


def start_scheduler():
    """启动调度器"""
    global scheduler
    if scheduler is None:
        scheduler = init_scheduler()
    return scheduler


def stop_scheduler():
    """停止调度器"""
    global scheduler
    if scheduler:
        scheduler.shutdown()
        logger.info("定时任务调度器已停止")
