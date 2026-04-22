<template>
  <div class="stock-list">
    <a-card :bordered="false">
      <!-- 搜索栏 -->
      <div class="search-bar">
        <a-space>
          <a-input-search
            v-model:value="searchKeyword"
            placeholder="搜索股票代码或名称"
            style="width: 300px"
            allow-clear
            @search="handleSearch"
          >
            <template #prefix>
              <SearchOutlined />
            </template>
          </a-input-search>
          
          <a-button @click="handleReset">重置</a-button>
          
          <a-divider type="vertical" />
          
          <a-button 
            type="primary" 
            :loading="fetchLoading"
            @click="showFetchModal"
          >
            <DownloadOutlined /> 手动获取数据
          </a-button>
        </a-space>
      </div>
      
      <!-- 股票列表表格 -->
      <a-table
        :columns="columns"
        :data-source="stockList"
        :loading="loading"
        :pagination="pagination"
        row-key="id"
        @change="handleTableChange"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'ticker'">
            <a @click="handleViewDetail(record.ticker)" style="font-weight: 500">
              {{ record.ticker }}
            </a>
          </template>
          
          <template v-if="column.key === 'name'">
            {{ record.name || '-' }}
          </template>
          
          <template v-if="column.key === 'market_cap'">
            {{ formatMarketCap(record.market_cap) }}
          </template>
          
          <template v-if="column.key === 'action'">
            <a-space>
              <a @click="handleViewDetail(record.ticker)">查看</a>
              <a-divider type="vertical" />
              <a 
                v-if="!isFavorite(record.ticker)"
                @click="handleAddFavorite(record.ticker)"
              >
                收藏
              </a>
              <a 
                v-else
                @click="handleRemoveFavorite(record.ticker)"
                style="color: #faad14"
              >
                已收藏
              </a>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>
    
    <!-- 数据抓取弹窗 -->
    <a-modal
      v-model:open="fetchModalVisible"
      title="手动获取数据"
      :confirm-loading="fetchLoading"
      @ok="handleFetchData"
      @cancel="fetchModalVisible = false"
    >
      <a-form :label-col="{ span: 6 }" :wrapper-col="{ span: 18 }">
        <a-form-item label="数据类型">
          <a-radio-group v-model:value="fetchType">
            <a-radio value="daily">每日更新（1年数据）</a-radio>
            <a-radio value="10year">10年历史数据</a-radio>
          </a-radio-group>
        </a-form-item>
        
        <a-alert
          v-if="fetchType === 'daily'"
          message="提示"
          description="将抓取所有股票的最近1年数据，用于每日增量更新。"
          type="info"
          show-icon
        />
        
        <a-alert
          v-else
          message="提示"
          description="将抓取所有股票的10年历史数据，耗时较长，建议在空闲时间执行。"
          type="warning"
          show-icon
        />
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { SearchOutlined, DownloadOutlined } from '@ant-design/icons-vue'
import { getStockList, fetchStockData, fetch10YearData, type Stock, type PageResult } from '@/api/stock'
import { useStockStore } from '@/stores/stock'

const router = useRouter()
const stockStore = useStockStore()

const loading = ref(false)
const searchKeyword = ref('')
const stockList = ref<Stock[]>([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 数据抓取相关
const fetchModalVisible = ref(false)
const fetchLoading = ref(false)
const fetchType = ref<'daily' | '10year'>('daily')

const columns = [
  {
    title: '股票代码',
    dataIndex: 'ticker',
    key: 'ticker',
    width: 120
  },
  {
    title: '股票名称',
    dataIndex: 'name',
    key: 'name',
    width: 200
  },
  {
    title: '行业板块',
    dataIndex: 'sector',
    key: 'sector',
    width: 180
  },
  {
    title: '行业',
    dataIndex: 'industry',
    key: 'industry',
    width: 200
  },
  {
    title: '市值',
    dataIndex: 'market_cap',
    key: 'market_cap',
    width: 150
  },
  {
    title: '更新时间',
    dataIndex: 'updated_at',
    key: 'updated_at',
    width: 180
  },
  {
    title: '操作',
    key: 'action',
    width: 150,
    fixed: 'right'
  }
]

const pagination = computed(() => ({
  current: currentPage.value,
  pageSize: pageSize.value,
  total: total.value,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`,
  pageSizeOptions: ['10', '20', '50', '100']
}))

// 加载股票列表
const loadStockList = async () => {
  loading.value = true
  try {
    const result = await getStockList({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value || undefined
    })
    
    stockList.value = result.data.items
    total.value = result.data.total
  } catch (error) {
    message.error('加载股票列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  currentPage.value = 1
  loadStockList()
}

// 重置
const handleReset = () => {
  searchKeyword.value = ''
  currentPage.value = 1
  loadStockList()
}

// 表格变化
const handleTableChange = (pag: any) => {
  currentPage.value = pag.current
  pageSize.value = pag.pageSize
  loadStockList()
}

// 查看详情
const handleViewDetail = (ticker: string) => {
  router.push(`/stock/${ticker}`)
}

// 格式化市值
const formatMarketCap = (value: number | null) => {
  if (!value) return '-'
  if (value >= 1e12) {
    return `$${(value / 1e12).toFixed(2)}T`
  }
  if (value >= 1e9) {
    return `$${(value / 1e9).toFixed(2)}B`
  }
  if (value >= 1e6) {
    return `$${(value / 1e6).toFixed(2)}M`
  }
  return `$${value.toFixed(0)}`
}

// 添加到自选
const handleAddFavorite = (ticker: string) => {
  stockStore.addFavorite(ticker)
  message.success('已添加到自选')
}

// 从自选移除
const handleRemoveFavorite = (ticker: string) => {
  stockStore.removeFavorite(ticker)
  message.success('已从自选移除')
}

// 检查是否已自选
const isFavorite = (ticker: string) => {
  return stockStore.isFavorite(ticker)
}

// 显示抓取弹窗
const showFetchModal = () => {
  fetchModalVisible.value = true
  fetchType.value = 'daily'
}

// 执行数据抓取
const handleFetchData = async () => {
  fetchLoading.value = true
  
  try {
    if (fetchType.value === '10year') {
      // 10年历史数据抓取
      const result = await fetch10YearData()
      message.success(result.message || '10年数据抓取任务已启动')
    } else {
      // 每日更新（1年数据）
      const result = await fetchStockData(undefined, '1y')
      message.success('数据抓取完成')
      // 刷新列表
      await loadStockList()
    }
    fetchModalVisible.value = false
  } catch (error: any) {
    message.error(error.response?.data?.detail || '数据抓取失败')
  } finally {
    fetchLoading.value = false
  }
}

onMounted(() => {
  loadStockList()
})
</script>

<style scoped>
.stock-list {
  width: 100%;
}

.search-bar {
  margin-bottom: 16px;
}

:deep(.ant-card) {
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.ant-table-thead > tr > th) {
  background: #f9fafb;
  color: var(--text-color-base);
  font-weight: 600;
  border-bottom: 2px solid var(--border-color);
}

:deep(.ant-table-tbody > tr:hover > td) {
  background: #f3f4f6;
}

:deep(.ant-btn-primary) {
  background: var(--primary-color);
  border-color: var(--primary-color);
}

:deep(.ant-btn-primary:hover) {
  background: var(--primary-color-hover);
  border-color: var(--primary-color-hover);
}

:deep(.ant-input-search .ant-input-affix-wrapper) {
  border-color: var(--border-color);
}

:deep(.ant-input-search .ant-input-affix-wrapper:focus),
:deep(.ant-input-search .ant-input-affix-wrapper-focused) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(17, 24, 39, 0.1);
}
</style>
