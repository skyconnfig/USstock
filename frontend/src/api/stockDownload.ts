import request from '@/utils/request'

export interface StockDownloadRequest {
  tickers: string[]
  start_date: string
  end_date: string
}

export interface DownloadProgress {
  status: string
  current: number
  total: number
  message: string
  details: Array<{
    ticker: string
    status: string
    message: string
  }>
  file_ready?: boolean
}

/**
 * 直接下载股票数据（返回Excel文件）
 */
export function downloadStocksExcel(data: StockDownloadRequest) {
  return request.post('/stocks/download', data, {
    responseType: 'blob'
  })
}

/**
 * 启动带进度的下载任务
 */
export function startDownloadWithProgress(data: StockDownloadRequest) {
  return request.post('/stocks/download-with-progress', data)
}

/**
 * 查询下载进度
 */
export function getDownloadProgress(taskId: string) {
  return request.get<any, DownloadProgress>(`/stocks/download/progress/${taskId}`)
}

/**
 * 获取已完成的下载文件
 */
export function getDownloadedFile(taskId: string) {
  return request.get(`/stocks/download/file/${taskId}`, {
    responseType: 'blob'
  })
}
