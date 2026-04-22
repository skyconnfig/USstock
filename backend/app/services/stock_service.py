import yfinance as yf
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import time
import random
from sqlmodel import Session, select
from app.models.database import Stock, StockHistory, DataFetchLog
from app.core.config import settings
from app.core.redis_client import redis_client


class StockDataService:
    """股票数据服务"""
    
    def __init__(self):
        self.default_period = settings.DEFAULT_PERIOD
        self.batch_size = settings.BATCH_SIZE
        self.request_delay = settings.REQUEST_DELAY
        self.max_retries = settings.MAX_RETRIES
    
    def fetch_single_stock(self, ticker: str, period: str = None) -> Optional[Dict]:
        """
        获取单只股票数据（带重试机制）
        
        Args:
            ticker: 股票代码
            period: 时间周期
            
        Returns:
            包含股票信息和历史数据的字典
        """
        period = period or self.default_period
        
        for attempt in range(self.max_retries):
            try:
                print(f"正在获取 {ticker} 的数据... (尝试 {attempt + 1}/{self.max_retries})")
                
                # 获取股票信息
                stock_info = yf.Ticker(ticker)
                
                # 获取历史数据
                history = stock_info.history(period=period)
                
                if history.empty:
                    print(f"警告: {ticker} 没有获取到历史数据")
                    return None
                
                # 获取股票基本信息
                info = stock_info.info
                
                result = {
                    'ticker': ticker,
                    'name': info.get('longName') or info.get('shortName'),
                    'sector': info.get('sector'),
                    'industry': info.get('industry'),
                    'market_cap': info.get('marketCap'),
                    'history': history
                }
                
                print(f"✓ 成功获取 {ticker} 的 {len(history)} 条历史数据")
                return result
                
            except Exception as e:
                error_msg = str(e)
                if "Too Many Requests" in error_msg or "Rate limited" in error_msg:
                    if attempt < self.max_retries - 1:
                        wait_time = (2 ** attempt) * 5 + random.uniform(1, 3)
                        print(f"  ⚠ 速率限制，等待 {wait_time:.1f} 秒后重试...")
                        time.sleep(wait_time)
                    else:
                        print(f"✗ 获取 {ticker} 数据失败（已达最大重试次数）")
                        return None
                else:
                    print(f"✗ 获取 {ticker} 数据时出错: {error_msg}")
                    return None
        
        return None
    
    def save_stock_to_db(self, session: Session, stock_data: Dict) -> bool:
        """
        保存股票数据到数据库
        
        Args:
            session: 数据库会话
            stock_data: 股票数据字典
            
        Returns:
            是否保存成功
        """
        try:
            ticker = stock_data['ticker']
            
            # 保存或更新股票基本信息
            stmt = select(Stock).where(Stock.ticker == ticker)
            existing_stock = session.exec(stmt).first()
            
            if existing_stock:
                existing_stock.name = stock_data.get('name')
                existing_stock.sector = stock_data.get('sector')
                existing_stock.industry = stock_data.get('industry')
                existing_stock.market_cap = stock_data.get('market_cap')
                existing_stock.updated_at = datetime.utcnow()
            else:
                new_stock = Stock(
                    ticker=ticker,
                    name=stock_data.get('name'),
                    sector=stock_data.get('sector'),
                    industry=stock_data.get('industry'),
                    market_cap=stock_data.get('market_cap')
                )
                session.add(new_stock)
            
            session.commit()
            
            # 保存历史数据
            history_df = stock_data['history']
            records_saved = 0
            
            for date, row in history_df.iterrows():
                date_str = date.strftime('%Y-%m-%d')
                
                # 检查是否已存在
                stmt = select(StockHistory).where(
                    (StockHistory.ticker == ticker) & 
                    (StockHistory.date == date_str)
                )
                existing = session.exec(stmt).first()
                
                if not existing:
                    history_record = StockHistory(
                        ticker=ticker,
                        date=date_str,
                        open=float(row['Open']),
                        high=float(row['High']),
                        low=float(row['Low']),
                        close=float(row['Close']),
                        volume=int(row['Volume']),
                        dividends=float(row.get('Dividends', 0)),
                        stock_splits=float(row.get('Stock Splits', 0))
                    )
                    session.add(history_record)
                    records_saved += 1
            
            session.commit()
            
            # 记录日志
            log = DataFetchLog(
                ticker=ticker,
                status='success',
                message=f'成功保存 {records_saved} 条新记录',
                records_count=records_saved
            )
            session.add(log)
            session.commit()
            
            print(f"✓ {ticker}: 保存 {records_saved} 条历史记录到数据库")
            
            # 清除缓存
            redis_client.delete(f"stock:{ticker}:history")
            redis_client.clear_pattern("stocks:list:*")
            
            return True
            
        except Exception as e:
            session.rollback()
            print(f"✗ 保存 {stock_data['ticker']} 数据失败: {str(e)}")
            
            # 记录失败日志
            try:
                log = DataFetchLog(
                    ticker=stock_data['ticker'],
                    status='failed',
                    message=str(e)
                )
                session.add(log)
                session.commit()
            except:
                pass
            
            return False
    
    def fetch_batch_stocks(self, tickers: List[str], period: str = None) -> Dict[str, pd.DataFrame]:
        """
        使用yfinance批量下载股票数据（最佳实践版本）
        
        Args:
            tickers: 股票代码列表
            period: 时间周期 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            {ticker: DataFrame} 字典，key为股票代码，value为历史数据
        """
        period = period or self.default_period
        batch_size = 5  # 每组5只股票（保守策略）
        
        print(f"\n开始批量下载 {len(tickers)} 只股票的历史数据...")
        print(f"批次大小: {batch_size}, 周期: {period}")
        print("="*70)
        
        all_data = {}
        failed_tickers = []
        
        # 将股票分组
        groups = [tickers[i:i + batch_size] for i in range(0, len(tickers), batch_size)]
        total_groups = len(groups)
        
        for group_idx, group in enumerate(groups, 1):
            print(f"\n📦 批次 [{group_idx}/{total_groups}]: {', '.join(group)}")
            
            # 指数退避重试机制
            max_retries = 3
            success = False
            
            for attempt in range(max_retries):
                try:
                    # 使用yfinance的download方法进行批量下载
                    print(f"  尝试 {attempt + 1}/{max_retries}...")
                    
                    data = yf.download(
                        tickers=group,
                        period=period,
                        interval='1d',
                        progress=False,  # 不显示进度条
                        threads=True,    # 启用多线程
                        group_by='ticker'  # 按股票代码分组
                    )
                    
                    if data is None or data.empty:
                        raise Exception("返回数据为空")
                    
                    # 解析批量下载的数据
                    for ticker in group:
                        try:
                            # yfinance批量下载返回的是MultiIndex DataFrame
                            if isinstance(data.columns, pd.MultiIndex):
                                ticker_data = data[ticker]
                            else:
                                # 如果只有一只股票，直接就是DataFrame
                                ticker_data = data
                            
                            if ticker_data is not None and not ticker_data.empty:
                                all_data[ticker] = ticker_data
                                print(f"  ✓ {ticker}: {len(ticker_data)} 条记录")
                            else:
                                print(f"  ⚠ {ticker}: 无数据")
                                failed_tickers.append(ticker)
                        except Exception as e:
                            print(f"  ✗ {ticker}: 解析失败 - {str(e)}")
                            failed_tickers.append(ticker)
                    
                    success = True
                    break  # 成功则跳出重试循环
                    
                except Exception as e:
                    error_msg = str(e)
                    print(f"  ⚠ 批次下载失败: {error_msg}")
                    
                    # 判断是否是速率限制错误
                    if "Too Many Requests" in error_msg or "Rate limited" in error_msg or "429" in error_msg:
                        if attempt < max_retries - 1:
                            # 指数退避：2^attempt * 5秒 + 随机延迟
                            wait_time = (2 ** attempt) * 5 + random.uniform(2, 5)
                            print(f"  ⏳ 遇到限流，等待 {wait_time:.1f} 秒后重试...")
                            time.sleep(wait_time)
                        else:
                            print(f"  ✗ 批次已达最大重试次数，跳过该批次")
                            failed_tickers.extend(group)
                    else:
                        # 其他错误，也进行重试
                        if attempt < max_retries - 1:
                            wait_time = 3 + random.uniform(1, 3)
                            print(f"  ⏳ 等待 {wait_time:.1f} 秒后重试...")
                            time.sleep(wait_time)
                        else:
                            print(f"  ✗ 批次处理失败，跳过")
                            failed_tickers.extend(group)
            
            # 批次间延迟（避免连续请求触发限流）
            if group_idx < total_groups:
                delay = random.uniform(3, 6)  # 3-6秒随机延迟
                print(f"  ⏱ 批次间隔: 等待 {delay:.1f} 秒...")
                time.sleep(delay)
        
        # 打印总结
        print(f"\n{'='*70}")
        print(f"📊 批量下载完成:")
        print(f"  ✓ 成功: {len(all_data)} 只股票")
        print(f"  ✗ 失败: {len(failed_tickers)} 只股票")
        if failed_tickers:
            print(f"  失败列表: {', '.join(failed_tickers)}")
        print(f"{'='*70}\n")
        
        return all_data
    
    def fetch_and_save_stocks(self, session: Session, tickers: List[str], period: str = None) -> Dict:
        """
        批量获取并保存股票数据（使用batch download优化版）
        
        Args:
            session: 数据库会话
            tickers: 股票代码列表
            period: 时间周期
            
        Returns:
            统计信息
        """
        success_count = 0
        fail_count = 0
        total = len(tickers)
        
        # 使用批量下载
        batch_data = self.fetch_batch_stocks(tickers, period)
        
        # 保存每只股票的数据到数据库
        for ticker, history_df in batch_data.items():
            try:
                # 获取股票基本信息
                stock_info = yf.Ticker(ticker)
                info = stock_info.info
                
                stock_data = {
                    'ticker': ticker,
                    'name': info.get('longName') or info.get('shortName'),
                    'sector': info.get('sector'),
                    'industry': info.get('industry'),
                    'market_cap': info.get('marketCap'),
                    'history': history_df
                }
                
                # 保存到数据库
                if self.save_stock_to_db(session, stock_data):
                    success_count += 1
                else:
                    fail_count += 1
                    
            except Exception as e:
                print(f"✗ 保存 {ticker} 数据失败: {str(e)}")
                fail_count += 1
                
                # 记录失败日志
                try:
                    log = DataFetchLog(
                        ticker=ticker,
                        status='failed',
                        message=str(e)
                    )
                    session.add(log)
                    session.commit()
                except:
                    pass
        
        # 计算未下载的股票
        missing_count = total - len(batch_data)
        if missing_count > 0:
            fail_count += missing_count
        
        print(f"\n{'='*70}")
        print(f"💾 数据保存完成:")
        print(f"  ✓ 成功: {success_count} 只")
        print(f"  ✗ 失败: {fail_count} 只")
        print(f"{'='*70}\n")
        
        return {
            'total': total,
            'success': success_count,
            'failed': fail_count
        }
    
    def get_default_tickers(self) -> List[str]:
        """获取默认的股票代码列表"""
        return [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',
            'META', 'NVDA', 'JPM', 'V', 'WMT',
            'DIS', 'NFLX', 'BA', 'IBM', 'INTC',
            'PFE', 'KO', 'PEP', 'CSCO', 'ORCL'
        ]


# 全局实例
stock_data_service = StockDataService()
