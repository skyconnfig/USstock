import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os
import time
import random


def get_stock_data(ticker, period="10y", max_retries=3):
    """
    获取指定股票的历史数据（带重试机制）
    
    参数:
    ticker: 股票代码 (例如: 'AAPL', 'MSFT', 'GOOGL')
    period: 时间周期 (默认10年)
    max_retries: 最大重试次数
    
    返回:
    DataFrame包含股票历史数据
    """
    for attempt in range(max_retries):
        try:
            print(f"正在获取 {ticker} 的数据... (尝试 {attempt + 1}/{max_retries})")
            stock = yf.Ticker(ticker)
            data = stock.history(period=period)
            
            if data.empty:
                print(f"警告: {ticker} 没有获取到数据")
                return None
            
            # 重置索引，将日期变为列
            data.reset_index(inplace=True)
            
            # 格式化日期列
            data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')
            
            # 添加股票代码列
            data.insert(0, 'Ticker', ticker)
            
            print(f"✓ 成功获取 {ticker} 的 {len(data)} 条数据")
            return data
            
        except Exception as e:
            error_msg = str(e)
            if "Too Many Requests" in error_msg or "Rate limited" in error_msg:
                if attempt < max_retries - 1:
                    # 指数退避 + 随机抖动
                    wait_time = (2 ** attempt) * 5 + random.uniform(1, 3)
                    print(f"  ⚠ 速率限制，等待 {wait_time:.1f} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    print(f"✗ 获取 {ticker} 数据失败（已达最大重试次数）: {error_msg}")
                    return None
            else:
                print(f"✗ 获取 {ticker} 数据时出错: {error_msg}")
                return None
    
    return None


def get_multiple_stocks_data(tickers, period="10y", base_delay=3):
    """
    获取多只股票的历史数据（带智能延迟）
    
    参数:
    tickers: 股票代码列表
    period: 时间周期
    base_delay: 基础延迟时间(秒)，会添加随机抖动
    
    返回:
    合并后的DataFrame
    """
    all_data = []
    success_count = 0
    fail_count = 0
    total = len(tickers)
    
    for i, ticker in enumerate(tickers, 1):
        print(f"\n进度: [{i}/{total}]")
        data = get_stock_data(ticker, period)
        if data is not None:
            all_data.append(data)
            success_count += 1
        else:
            fail_count += 1
        
        # 添加延迟（基础延迟 + 随机抖动），避免请求过于频繁
        if i < total:  # 最后一个不需要延迟
            delay = base_delay + random.uniform(1, 3)
            print(f"  等待 {delay:.1f} 秒...")
            time.sleep(delay)
    
    print(f"\n{'='*60}")
    print(f"抓取完成统计:")
    print(f"  成功: {success_count} 只股票")
    print(f"  失败: {fail_count} 只股票")
    print(f"{'='*60}")
    
    if all_data:
        combined_data = pd.concat(all_data, ignore_index=True)
        return combined_data
    else:
        return None


def save_to_excel(data, filename="us_stocks_10years.xlsx"):
    """
    将数据保存为Excel文件
    
    参数:
    data: DataFrame数据
    filename: 输出文件名
    """
    try:
        # 创建output目录（如果不存在）
        output_dir = "output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filepath = os.path.join(output_dir, filename)
        
        # 保存到Excel
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            data.to_excel(writer, index=False, sheet_name='Stock Data')
            
            # 获取工作表并调整列宽
            worksheet = writer.sheets['Stock Data']
            for column_cells in worksheet.columns:
                max_length = 0
                column_letter = column_cells[0].column_letter
                for cell in column_cells:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"\n数据已成功保存到: {filepath}")
        print(f"总共保存了 {len(data)} 条记录")
        return filepath
        
    except Exception as e:
        print(f"保存Excel文件时出错: {str(e)}")
        return None


def main():
    """
    主函数：抓取美股近10年数据并保存为Excel
    """
    print("="*60)
    print("美股近10年数据抓取程序")
    print("="*60)
    
    # 定义要抓取的股票代码列表
    # 这里以一些知名美股为例，你可以根据需要添加更多股票代码
    tickers = [
        'AAPL',   # Apple
        'MSFT',   # Microsoft
        'GOOGL',  # Google/Alphabet
        'AMZN',   # Amazon
        'TSLA',   # Tesla
        'META',   # Meta/Facebook
        'NVDA',   # NVIDIA
        'JPM',    # JPMorgan Chase
        'V',      # Visa
        'WMT',    # Walmart
        'DIS',    # Disney
        'NFLX',   # Netflix
        'BA',     # Boeing
        'IBM',    # IBM
        'INTC',   # Intel
    ]
    
    print(f"\n准备抓取 {len(tickers)} 只股票的数据...")
    print(f"时间范围: 近10年")
    print(f"股票代码: {', '.join(tickers)}")
    print(f"\n提示: 为避免速率限制，程序会在请求间自动添加延迟")
    print(f"      如果仍然遇到限制，可以增加 base_delay 参数\n")
    
    # 获取所有股票数据（base_delay=3秒 + 随机抖动）
    start_time = time.time()
    stock_data = get_multiple_stocks_data(tickers, period="10y", base_delay=3)
    end_time = time.time()
    
    if stock_data is not None and not stock_data.empty:
        print(f"\n数据获取完成！耗时: {end_time - start_time:.2f} 秒")
        print(f"数据概览:")
        print(stock_data.head())
        print(f"\n数据统计:")
        print(f"总记录数: {len(stock_data)}")
        print(f"股票数量: {stock_data['Ticker'].nunique()}")
        print(f"日期范围: {stock_data['Date'].min()} 至 {stock_data['Date'].max()}")
        
        # 保存为Excel
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"us_stocks_10years_{timestamp}.xlsx"
        save_to_excel(stock_data, filename)
        
    else:
        print("\n错误: 未能获取到任何股票数据")


if __name__ == '__main__':
    main()
