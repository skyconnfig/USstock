"""
股票数据导出服务
提供批量下载和Excel导出功能
"""
import yfinance as yf
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import time
import random
import io
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
import logging
from app.core.proxy import proxy_config, get_yfinance_session

logger = logging.getLogger(__name__)


class StockExportService:
    """股票数据导出服务"""
    
    def __init__(self):
        self.batch_size = 5  # 每批5只股票
        self.min_delay = 3   # 最小延迟3秒
        self.max_delay = 6   # 最大延迟6秒
        self.max_retries = 3 # 最大重试次数
    
    def download_stock_data(
        self, 
        tickers: List[str], 
        start_date: str, 
        end_date: str,
        progress_callback=None
    ) -> Dict[str, pd.DataFrame]:
        """
        批量下载股票历史数据
        
        Args:
            tickers: 股票代码列表
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            progress_callback: 进度回调函数 callback(current, total, ticker, status)
            
        Returns:
            {ticker: DataFrame} 字典
        """
        logger.info(f"开始下载 {len(tickers)} 只股票的数据: {start_date} 到 {end_date}")
        if proxy_config:
            logger.info(f"使用代理: {proxy_config}")
        else:
            logger.warning("未配置代理，如果在国内可能无法访问Yahoo Finance")
        
        all_data = {}
        failed_tickers = []
        
        # 将股票分组
        groups = [tickers[i:i + self.batch_size] for i in range(0, len(tickers), self.batch_size)]
        total_groups = len(groups)
        total_stocks = len(tickers)
        processed = 0
        
        for group_idx, group in enumerate(groups, 1):
            logger.info(f"处理批次 [{group_idx}/{total_groups}]: {', '.join(group)}")
            
            # 指数退避重试
            success = False
            for attempt in range(self.max_retries):
                try:
                    logger.info(f"  尝试 {attempt + 1}/{self.max_retries}...")
                    
                    # 新版yfinance不再支持传入自定义session，使用环境变量配置代理
                    # yfinance会自动使用curl_cffi处理请求
                    # 批量下载（不传session参数）
                    data = yf.download(
                        tickers=group,
                        start=start_date,
                        end=end_date,
                        interval='1d',
                        progress=False,
                        threads=True,
                        group_by='ticker'
                    )
                    
                    if data is None or data.empty:
                        raise Exception("返回数据为空")
                    
                    # 解析数据
                    for ticker in group:
                        try:
                            if isinstance(data.columns, pd.MultiIndex):
                                ticker_data = data[ticker]
                            else:
                                ticker_data = data
                            
                            if ticker_data is not None and not ticker_data.empty:
                                all_data[ticker] = ticker_data
                                processed += 1
                                
                                # 调用进度回调
                                if progress_callback:
                                    progress_callback(processed, total_stocks, ticker, 'success')
                                
                                logger.info(f"  ✓ {ticker}: {len(ticker_data)} 条记录")
                            else:
                                logger.warning(f"  ⚠ {ticker}: 无数据")
                                failed_tickers.append(ticker)
                                if progress_callback:
                                    progress_callback(processed, total_stocks, ticker, 'no_data')
                        except Exception as e:
                            logger.error(f"  ✗ {ticker}: 解析失败 - {str(e)}")
                            failed_tickers.append(ticker)
                            if progress_callback:
                                progress_callback(processed, total_stocks, ticker, 'error')
                    
                    success = True
                    break
                    
                except Exception as e:
                    error_msg = str(e)
                    logger.warning(f"  ⚠ 批次下载失败: {error_msg}")
                    
                    # 检测常见错误类型
                    if "curl_cffi" in error_msg or "session" in error_msg.lower():
                        logger.error("  ✗ 检测到 yfinance session 错误，请确保已安装 curl_cffi")
                        logger.error("  ✗ 运行: pip install curl_cffi>=0.5.10")
                    
                    if "Too Many Requests" in error_msg or "Rate limited" in error_msg or "429" in error_msg:
                        if attempt < self.max_retries - 1:
                            wait_time = (2 ** attempt) * 5 + random.uniform(2, 5)
                            logger.info(f"  ⏳ 遇到限流，等待 {wait_time:.1f} 秒...")
                            time.sleep(wait_time)
                        else:
                            logger.error(f"  ✗ 批次已达最大重试次数")
                            failed_tickers.extend(group)
                            for ticker in group:
                                if progress_callback:
                                    progress_callback(processed, total_stocks, ticker, 'failed')
                    elif "proxy" in error_msg.lower() or "connect" in error_msg.lower():
                        logger.error(f"  ✗ 代理连接失败，请检查代理配置")
                        if attempt < self.max_retries - 1:
                            wait_time = 3 + random.uniform(1, 3)
                            logger.info(f"  ⏳ 等待 {wait_time:.1f} 秒后重试...")
                            time.sleep(wait_time)
                        else:
                            failed_tickers.extend(group)
                            for ticker in group:
                                if progress_callback:
                                    progress_callback(processed, total_stocks, ticker, 'failed')
                    else:
                        if attempt < self.max_retries - 1:
                            wait_time = 3 + random.uniform(1, 3)
                            logger.info(f"  ⏳ 等待 {wait_time:.1f} 秒后重试...")
                            time.sleep(wait_time)
                        else:
                            logger.error(f"  ✗ 批次处理失败: {error_msg}")
                            failed_tickers.extend(group)
                            for ticker in group:
                                if progress_callback:
                                    progress_callback(processed, total_stocks, ticker, 'failed')
            
            # 批次间延迟
            if group_idx < total_groups:
                delay = random.uniform(self.min_delay, self.max_delay)
                logger.info(f"  ⏱ 批次间隔: 等待 {delay:.1f} 秒...")
                time.sleep(delay)
        
        logger.info(f"下载完成: 成功 {len(all_data)}, 失败 {len(failed_tickers)}")
        
        return all_data
    
    def export_to_excel(self, stock_data: Dict[str, pd.DataFrame]) -> bytes:
        """
        将股票数据导出为Excel文件（每个股票一个sheet）
        
        Args:
            stock_data: {ticker: DataFrame} 字典
            
        Returns:
            Excel文件的字节数据
        """
        logger.info(f"开始导出 {len(stock_data)} 只股票到Excel...")
        
        # 创建工作簿
        wb = Workbook()
        wb.remove(wb.active)  # 删除默认sheet
        
        for ticker, df in stock_data.items():
            try:
                # 创建新的sheet
                ws = wb.create_sheet(title=ticker[:31])  # Excel sheet名称最多31字符
                
                # 重置索引，使日期成为列
                df_reset = df.reset_index()
                
                # 重命名列
                column_mapping = {
                    'Date': '日期',
                    'Open': '开盘价',
                    'High': '最高价',
                    'Low': '最低价',
                    'Close': '收盘价',
                    'Volume': '成交量',
                    'Dividends': '股息',
                    'Stock Splits': '股票拆分'
                }
                df_reset.rename(columns=column_mapping, inplace=True)
                
                # 格式化日期
                if '日期' in df_reset.columns:
                    df_reset['日期'] = pd.to_datetime(df_reset['日期']).dt.strftime('%Y-%m-%d')
                
                # 写入数据
                for r in dataframe_to_rows(df_reset, index=False, header=True):
                    ws.append(r)
                
                # 调整列宽
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                logger.info(f"  ✓ {ticker}: {len(df)} 行数据")
                
            except Exception as e:
                logger.error(f"  ✗ {ticker} 导出失败: {str(e)}")
        
        # 保存到字节流
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        logger.info(f"Excel文件生成完成: {len(output.getvalue())} 字节")
        
        return output.getvalue()
    
    def download_and_export(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        progress_callback=None
    ) -> bytes:
        """
        下载股票数据并导出为Excel
        
        Args:
            tickers: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            progress_callback: 进度回调
            
        Returns:
            Excel文件字节数据
        """
        # 下载数据
        stock_data = self.download_stock_data(
            tickers=tickers,
            start_date=start_date,
            end_date=end_date,
            progress_callback=progress_callback
        )
        
        if not stock_data:
            raise Exception("没有成功下载任何股票数据")
        
        # 导出为Excel
        excel_bytes = self.export_to_excel(stock_data)
        
        return excel_bytes


# 全局实例
stock_export_service = StockExportService()
