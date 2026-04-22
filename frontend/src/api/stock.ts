import request from '@/utils/request'

export interface Stock {
  id: number
  ticker: string
  name: string | null
  sector: string | null
  industry: string | null
  market_cap: number | null
  created_at: string
  updated_at: string
}

export interface StockHistory {
  id: number
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
  dividends: number
  stock_splits: number
}

export interface PageParams {
  page: number
  page_size: number
  keyword?: string
}

export interface PageResult<T> {
  total: number
  page: number
  page_size: number
  items: T[]
}

/**
 * 获取股票列表
 */
export function getStockList(params: PageParams) {
  return request.get<any, { data: PageResult<Stock> }>('/stocks/list', { params })
}

/**
 * 获取股票详情
 */
export function getStockDetail(ticker: string) {
  return request.get<any, { data: Stock }>(`/stocks/${ticker}`)
}

/**
 * 获取股票历史数据
 */
export function getStockHistory(
  ticker: string,
  params?: {
    start_date?: string
    end_date?: string
    limit?: number
  }
) {
  return request.get<any, { data: { ticker: string; count: number; data: StockHistory[] } }>(
    `/stocks/${ticker}/history`,
    { params }
  )
}

/**
 * 搜索建议
 */
export function getSearchSuggestions(q: string, limit: number = 10) {
  return request.get<any, { data: { suggestions: Array<{ ticker: string; name: string }> } }>(
    '/stocks/search/suggest',
    { params: { q, limit } }
  )
}

/**
 * 手动触发数据抓取
 */
export function fetchStockData(tickers?: string[], period: string = '10y') {
  return request.post('/stocks/fetch', null, {
    params: { tickers, period }
  })
}

/**
 * 手动触发10年历史数据抓取
 */
export function fetch10YearData() {
  return request.post('/stocks/fetch-10year')
}
