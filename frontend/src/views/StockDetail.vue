<template>
  <div class="stock-detail">
    <a-spin :spinning="loading">
      <!-- 股票基本信息卡片 -->
      <a-card :bordered="false" style="margin-bottom: 16px">
        <div style="display: flex; justify-content: space-between; align-items: center">
          <div>
            <h2 style="margin: 0 0 8px 0">
              {{ stockInfo?.ticker }}
              <span style="color: #666; font-size: 16px; margin-left: 8px">
                {{ stockInfo?.name }}
              </span>
            </h2>
            <p style="margin: 0; color: #999">
              {{ stockInfo?.sector }} / {{ stockInfo?.industry }}
            </p>
          </div>
          
          <a-space>
            <a-button 
              v-if="!isFavorite(ticker)"
              type="primary"
              @click="handleAddFavorite"
            >
              <template #icon><StarOutlined /></template>
              添加到自选
            </a-button>
            <a-button 
              v-else
              type="default"
              @click="handleRemoveFavorite"
            >
              <template #icon><StarFilled /></template>
              已收藏
            </a-button>
            
            <a-button @click="loadData">
              <template #icon><ReloadOutlined /></template>
              刷新
            </a-button>
          </a-space>
        </div>
      </a-card>
      
      <!-- K线图卡片 -->
      <a-card :bordered="false" title="K线图">
        <template #extra>
          <a-radio-group v-model:value="periodLimit" button-style="solid" @change="handlePeriodChange">
            <a-radio-button :value="100">3个月</a-radio-button>
            <a-radio-button :value="250">1年</a-radio-button>
            <a-radio-button :value="500">2年</a-radio-button>
            <a-radio-button :value="1000">全部</a-radio-button>
          </a-radio-group>
        </template>
        
        <KLineChart v-if="historyData.length" :data="historyData" :height="550" />
        <a-empty v-else description="暂无数据" />
      </a-card>
      
      <!-- 历史数据表格 -->
      <a-card :bordered="false" title="历史数据" style="margin-top: 16px">
        <a-table
          :columns="columns"
          :data-source="historyData.slice().reverse()"
          :pagination="{
            pageSize: 20,
            showTotal: (total: number) => `共 ${total} 条`
          }"
          row-key="id"
          size="small"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'change'">
              <span :style="{ color: getChangeColor(record) }">
                {{ getChangeValue(record) }}%
              </span>
            </template>
          </template>
        </a-table>
      </a-card>
    </a-spin>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { message } from 'ant-design-vue'
import { StarOutlined, StarFilled, ReloadOutlined } from '@ant-design/icons-vue'
import { getStockDetail, getStockHistory, type Stock, type StockHistory } from '@/api/stock'
import { useStockStore } from '@/stores/stock'
import KLineChart from '@/components/KLineChart.vue'

const route = useRoute()
const stockStore = useStockStore()

const ticker = ref(route.params.ticker as string)
const loading = ref(false)
const stockInfo = ref<Stock | null>(null)
const historyData = ref<StockHistory[]>([])
const periodLimit = ref(1000)

const columns = [
  {
    title: '日期',
    dataIndex: 'date',
    key: 'date',
    width: 120
  },
  {
    title: '开盘价',
    dataIndex: 'open',
    key: 'open',
    width: 100
  },
  {
    title: '最高价',
    dataIndex: 'high',
    key: 'high',
    width: 100
  },
  {
    title: '最低价',
    dataIndex: 'low',
    key: 'low',
    width: 100
  },
  {
    title: '收盘价',
    dataIndex: 'close',
    key: 'close',
    width: 100
  },
  {
    title: '成交量',
    dataIndex: 'volume',
    key: 'volume',
    width: 120
  },
  {
    title: '涨跌幅',
    key: 'change',
    width: 100
  }
]

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    // 并行加载股票信息和历史数据
    const [infoResult, historyResult] = await Promise.all([
      getStockDetail(ticker.value),
      getStockHistory(ticker.value, { limit: periodLimit.value })
    ])
    
    stockInfo.value = infoResult.data
    historyData.value = historyResult.data.data
  } catch (error) {
    message.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 周期切换
const handlePeriodChange = () => {
  loadData()
}

// 计算涨跌幅
const getChangeValue = (record: StockHistory) => {
  const index = historyData.value.findIndex(item => item.id === record.id)
  if (index <= 0) return '0.00'
  
  const prev = historyData.value[index - 1]
  const change = ((record.close - prev.close) / prev.close * 100)
  return change.toFixed(2)
}

// 获取涨跌颜色
const getChangeColor = (record: StockHistory) => {
  const change = parseFloat(getChangeValue(record))
  if (change > 0) return '#ef232a'
  if (change < 0) return '#14b143'
  return '#666'
}

// 添加到自选
const handleAddFavorite = () => {
  stockStore.addFavorite(ticker.value)
  message.success('已添加到自选')
}

// 从自选移除
const handleRemoveFavorite = () => {
  stockStore.removeFavorite(ticker.value)
  message.success('已从自选移除')
}

// 检查是否已自选
const isFavorite = (ticker: string) => {
  return stockStore.isFavorite(ticker)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.stock-detail {
  width: 100%;
}

:deep(.ant-card) {
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.ant-card-head) {
  border-bottom: 2px solid var(--border-color);
  font-weight: 600;
  color: var(--text-color-base);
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

:deep(.ant-radio-button-wrapper-checked) {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

:deep(.ant-radio-button-wrapper:hover) {
  color: var(--primary-color);
}
</style>
