"""
股票数据下载API
提供批量下载和Excel导出接口
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import io
import json
import logging
from datetime import datetime
from app.services.stock_export_service import stock_export_service
from app.core.proxy import proxy_config, test_proxy_connection

router = APIRouter(prefix="/stocks", tags=["股票数据下载"])
logger = logging.getLogger(__name__)


# ==================== 请求/响应模型 ====================

class StockDownloadRequest(BaseModel):
    """股票下载请求"""
    tickers: List[str] = Field(..., min_items=1, max_items=100, description="股票代码列表")
    start_date: str = Field(..., description="开始日期 (YYYY-MM-DD)")
    end_date: str = Field(..., description="结束日期 (YYYY-MM-DD)")


class ProgressUpdate(BaseModel):
    """进度更新"""
    current: int
    total: int
    ticker: str
    status: str  # success, error, no_data, failed
    message: str


# 全局进度存储（生产环境建议使用Redis）
download_progress = {}


# ==================== API接口 ====================

@router.post("/download")
async def download_stocks_excel(
    request: StockDownloadRequest,
    background_tasks: BackgroundTasks
):
    """
    批量下载股票数据并导出为Excel
    
    - 支持最多100只股票
    - 自动分批处理（每批5只）
    - 批次间随机延迟3-6秒
    - 指数退避重试机制（最多3次）
    - 返回Excel文件，每个股票一个sheet
    """
    try:
        # 验证日期格式
        try:
            start_dt = datetime.strptime(request.start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(request.end_date, '%Y-%m-%d')
        except ValueError:
            raise HTTPException(status_code=400, detail="日期格式错误，请使用 YYYY-MM-DD 格式")
        
        if start_dt >= end_dt:
            raise HTTPException(status_code=400, detail="开始日期必须早于结束日期")
        
        # 生成任务ID
        task_id = f"download_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 初始化进度
        download_progress[task_id] = {
            'status': 'processing',
            'current': 0,
            'total': len(request.tickers),
            'message': '开始下载...',
            'details': []
        }
        
        logger.info(f"开始下载任务 {task_id}: {len(request.tickers)} 只股票")
        
        # 定义进度回调
        def progress_callback(current, total, ticker, status):
            status_map = {
                'success': '成功',
                'error': '错误',
                'no_data': '无数据',
                'failed': '失败'
            }
            
            download_progress[task_id]['current'] = current
            download_progress[task_id]['total'] = total
            download_progress[task_id]['message'] = f'正在处理: {ticker}'
            download_progress[task_id]['details'].append({
                'ticker': ticker,
                'status': status,
                'message': status_map.get(status, status)
            })
        
        # 执行下载和导出
        excel_bytes = stock_export_service.download_and_export(
            tickers=request.tickers,
            start_date=request.start_date,
            end_date=request.end_date,
            progress_callback=progress_callback
        )
        
        # 更新进度
        download_progress[task_id]['status'] = 'completed'
        download_progress[task_id]['message'] = '下载完成'
        
        logger.info(f"下载任务 {task_id} 完成")
        
        # 生成文件名
        filename = f"stocks_{request.start_date}_to_{request.end_date}.xlsx"
        
        # 返回Excel文件
        return StreamingResponse(
            io.BytesIO(excel_bytes),
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"'
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"下载失败: {str(e)}")


@router.get("/download/progress/{task_id}")
async def get_download_progress(task_id: str):
    """
    获取下载进度
    
    Args:
        task_id: 任务ID
        
    Returns:
        进度信息（不包含文件数据）
    """
    if task_id not in download_progress:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 返回进度信息，但不包含文件二进制数据
    progress = download_progress[task_id].copy()
    
    # 移除文件数据（太大且无法JSON序列化）
    if 'file_data' in progress:
        del progress['file_data']
    
    return progress


@router.post("/download-with-progress")
async def download_stocks_with_progress(
    request: StockDownloadRequest,
    background_tasks: BackgroundTasks
):
    """
    批量下载股票数据（带进度查询）
    
    此接口立即返回任务ID，前端可以通过 /download/progress/{task_id} 查询进度
    下载完成后，需要再次调用此接口获取文件（或从其他接口获取）
    
    注意：这是一个简化版本，实际生产环境应该使用WebSocket或SSE推送进度
    """
    try:
        # 验证日期格式
        try:
            start_dt = datetime.strptime(request.start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(request.end_date, '%Y-%m-%d')
        except ValueError:
            raise HTTPException(status_code=400, detail="日期格式错误，请使用 YYYY-MM-DD 格式")
        
        if start_dt >= end_dt:
            raise HTTPException(status_code=400, detail="开始日期必须早于结束日期")
        
        # 生成任务ID
        task_id = f"download_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 初始化进度
        download_progress[task_id] = {
            'status': 'queued',
            'current': 0,
            'total': len(request.tickers),
            'message': '任务已加入队列',
            'details': [],
            'file_ready': False
        }
        
        # 在后台执行下载
        def background_download():
            try:
                download_progress[task_id]['status'] = 'processing'
                download_progress[task_id]['message'] = '开始下载...'
                
                def progress_callback(current, total, ticker, status):
                    status_map = {
                        'success': '成功',
                        'error': '错误',
                        'no_data': '无数据',
                        'failed': '失败'
                    }
                    
                    download_progress[task_id]['current'] = current
                    download_progress[task_id]['total'] = total
                    download_progress[task_id]['message'] = f'正在处理: {ticker}'
                    download_progress[task_id]['details'].append({
                        'ticker': ticker,
                        'status': status,
                        'message': status_map.get(status, status)
                    })
                
                # 执行下载
                excel_bytes = stock_export_service.download_and_export(
                    tickers=request.tickers,
                    start_date=request.start_date,
                    end_date=request.end_date,
                    progress_callback=progress_callback
                )
                
                # 保存文件到内存（实际应该保存到文件或对象存储）
                download_progress[task_id]['file_data'] = excel_bytes
                download_progress[task_id]['file_ready'] = True
                download_progress[task_id]['status'] = 'completed'
                download_progress[task_id]['message'] = '下载完成'
                
            except Exception as e:
                download_progress[task_id]['status'] = 'failed'
                download_progress[task_id]['message'] = f'下载失败: {str(e)}'
                logger.error(f"后台下载失败: {str(e)}", exc_info=True)
        
        # 启动后台任务
        background_tasks.add_task(background_download)
        
        return {
            'code': 200,
            'message': '任务已启动',
            'data': {
                'task_id': task_id,
                'total': len(request.tickers)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"启动下载任务失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"启动任务失败: {str(e)}")


@router.get("/download/file/{task_id}")
async def get_downloaded_file(task_id: str):
    """
    获取已完成的下载文件
    
    Args:
        task_id: 任务ID
        
    Returns:
        Excel文件
    """
    if task_id not in download_progress:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    progress = download_progress[task_id]
    
    if progress['status'] != 'completed':
        raise HTTPException(status_code=400, detail=f"任务未完成，当前状态: {progress['status']}")
    
    if not progress.get('file_ready'):
        raise HTTPException(status_code=400, detail="文件尚未准备好")
    
    # 生成文件名
    filename = f"stocks_{task_id}.xlsx"
    
    return StreamingResponse(
        io.BytesIO(progress['file_data']),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
    )


@router.get("/proxy/test")
async def test_proxy():
    """
    测试代理连接
    
    Returns:
        代理测试结果
    """
    try:
        if not proxy_config:
            return {
                'code': 200,
                'message': '代理未启用',
                'data': {
                    'enabled': False,
                    'note': '如需访问Yahoo Finance，请配置代理'
                }
            }
        
        # 测试代理连接
        success = test_proxy_connection(proxy_config)
        
        return {
            'code': 200,
            'message': '测试完成',
            'data': {
                'enabled': True,
                'proxy_http': proxy_config.get('http'),
                'proxy_https': proxy_config.get('https'),
                'connection_ok': success
            }
        }
        
    except Exception as e:
        logger.error(f"代理测试失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"测试失败: {str(e)}")
