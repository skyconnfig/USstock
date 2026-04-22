<template>
  <div class="stock-download">
    <a-card title="股票数据下载" :bordered="false">
      <a-form
        :model="formState"
        layout="vertical"
        @finish="handleDownload"
      >
        <!-- 股票代码输入 -->
        <a-form-item
          label="股票代码列表"
          name="tickers"
          :rules="[{ required: true, message: '请输入股票代码' }]"
        >
          <a-textarea
            v-model:value="formState.tickersText"
            placeholder="请输入股票代码，每行一个或用逗号分隔&#10;例如：&#10;AAPL&#10;MSFT&#10;GOOGL&#10;&#10;或：AAPL, MSFT, GOOGL"
            :rows="6"
            @change="parseTickers"
          />
          <div class="ticker-count">
            已识别 {{ formState.tickers.length }} 只股票
          </div>
        </a-form-item>

        <!-- 日期范围 -->
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item
              label="开始日期"
              name="start_date"
              :rules="[{ required: true, message: '请选择开始日期' }]"
            >
              <a-date-picker
                v-model:value="formState.start_date"
                style="width: 100%"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                placeholder="选择开始日期"
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item
              label="结束日期"
              name="end_date"
              :rules="[{ required: true, message: '请选择结束日期' }]"
            >
              <a-date-picker
                v-model:value="formState.end_date"
                style="width: 100%"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                placeholder="选择结束日期"
              />
            </a-form-item>
          </a-col>
        </a-row>

        <!-- 快捷时间选择 -->
        <a-form-item>
          <a-space>
            <a-button size="small" @click="setDateRange('1y')">近1年</a-button>
            <a-button size="small" @click="setDateRange('3y')">近3年</a-button>
            <a-button size="small" @click="setDateRange('5y')">近5年</a-button>
            <a-button size="small" @click="setDateRange('10y')">近10年</a-button>
          </a-space>
        </a-form-item>

        <!-- 下载按钮 -->
        <a-form-item>
          <a-button
            type="primary"
            html-type="submit"
            :loading="downloading"
            size="large"
            block
          >
            <template #icon><DownloadOutlined /></template>
            {{ downloading ? '下载中...' : '开始下载' }}
          </a-button>
        </a-form-item>
      </a-form>

      <!-- 进度显示 -->
      <div v-if="downloadProgress" class="progress-section">
        <a-divider>下载进度</a-divider>
        
        <!-- 进度条 -->
        <a-progress
          :percent="progressPercent"
          :status="progressStatus"
          :stroke-color="{
            '0%': '#108ee9',
            '100%': '#87d068',
          }"
        />
        
        <!-- 进度信息 -->
        <div class="progress-info">
          <p>{{ downloadProgress.message }}</p>
          <p v-if="downloadProgress.status === 'processing'">
            已完成 {{ downloadProgress.current }} / {{ downloadProgress.total }}
          </p>
        </div>

        <!-- 详细状态 -->
        <div v-if="downloadProgress.details.length > 0" class="detail-list">
          <a-collapse>
            <a-collapse-panel key="1" header="查看详细状态">
              <a-list
                :data-source="downloadProgress.details"
                :pagination="{ pageSize: 10 }"
                size="small"
              >
                <template #renderItem="{ item }">
                  <a-list-item>
                    <a-tag :color="getStatusColor(item.status)">
                      {{ item.message }}
                    </a-tag>
                    <span style="margin-left: 8px">{{ item.ticker }}</span>
                  </a-list-item>
                </template>
              </a-list>
            </a-collapse-panel>
          </a-collapse>
        </div>
      </div>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { message } from 'ant-design-vue'
import { DownloadOutlined } from '@ant-design/icons-vue'
import dayjs from 'dayjs'
import {
  startDownloadWithProgress,
  getDownloadProgress,
  getDownloadedFile,
  type StockDownloadRequest
} from '@/api/stockDownload'

const downloading = ref(false)
const downloadProgress = ref<any>(null)
const progressTimer = ref<number | null>(null)
const currentTaskId = ref<string>('')

// 表单状态
const formState = reactive({
  tickersText: '',
  tickers: [] as string[],
  start_date: dayjs().subtract(10, 'year').format('YYYY-MM-DD'),
  end_date: dayjs().format('YYYY-MM-DD')
})

// 解析股票代码
const parseTickers = () => {
  const text = formState.tickersText
  if (!text.trim()) {
    formState.tickers = []
    return
  }

  // 支持换行、逗号、空格分隔
  const tickers = text
    .split(/[\n,，\s]+/)
    .map(t => t.trim().toUpperCase())
    .filter(t => t.length > 0)

  // 去重
  formState.tickers = [...new Set(tickers)]
}

// 设置日期范围
const setDateRange = (years: string) => {
  const yearsNum = parseInt(years)
  formState.start_date = dayjs().subtract(yearsNum, 'year').format('YYYY-MM-DD')
  formState.end_date = dayjs().format('YYYY-MM-DD')
  message.success(`已设置为近${yearsNum}年`)
}

// 计算进度百分比
const progressPercent = computed(() => {
  if (!downloadProgress.value || downloadProgress.value.total === 0) {
    return 0
  }
  return Math.round((downloadProgress.value.current / downloadProgress.value.total) * 100)
})

// 进度状态
const progressStatus = computed(() => {
  if (!downloadProgress.value) return 'active'
  switch (downloadProgress.value.status) {
    case 'completed':
      return 'success'
    case 'failed':
      return 'exception'
    default:
      return 'active'
  }
})

// 获取状态颜色
const getStatusColor = (status: string) => {
  const colorMap: Record<string, string> = {
    success: 'green',
    error: 'red',
    no_data: 'orange',
    failed: 'red'
  }
  return colorMap[status] || 'default'
}

// 轮询进度
const pollProgress = async (taskId: string) => {
  try {
    const progress = await getDownloadProgress(taskId)
    downloadProgress.value = progress

    // 如果完成或失败，停止轮询
    if (progress.status === 'completed' || progress.status === 'failed') {
      if (progressTimer.value) {
        clearInterval(progressTimer.value)
        progressTimer.value = null
      }

      if (progress.status === 'completed' && progress.file_ready) {
        // 下载文件
        await downloadFile(taskId)
        downloading.value = false
        message.success('下载完成！')
      } else if (progress.status === 'failed') {
        downloading.value = false
        message.error(progress.message || '下载失败')
      }
    }
  } catch (error) {
    console.error('获取进度失败:', error)
  }
}

// 下载文件
const downloadFile = async (taskId: string) => {
  try {
    const response = await getDownloadedFile(taskId)
    
    // 创建下载链接
    const blob = new Blob([response as any], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `stocks_${taskId}.xlsx`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('下载文件失败:', error)
    message.error('下载文件失败')
  }
}

// 处理下载
const handleDownload = async () => {
  if (formState.tickers.length === 0) {
    message.warning('请至少输入一只股票代码')
    return
  }

  if (formState.tickers.length > 100) {
    message.warning('最多支持100只股票同时下载')
    return
  }

  downloading.value = true
  downloadProgress.value = null
  
  try {
    const requestData: StockDownloadRequest = {
      tickers: formState.tickers,
      start_date: formState.start_date,
      end_date: formState.end_date
    }

    // 启动下载任务
    const result = await startDownloadWithProgress(requestData)
    currentTaskId.value = result.data.task_id
    
    message.info('下载任务已启动，请稍候...')

    // 开始轮询进度（每秒查询一次）
    progressTimer.value = window.setInterval(() => {
      pollProgress(currentTaskId.value)
    }, 1000)

  } catch (error: any) {
    console.error('启动下载失败:', error)
    message.error(error.response?.data?.detail || '启动下载失败')
    downloading.value = false
  }
}
</script>

<style scoped>
.stock-download {
  width: 100%;
}

.ticker-count {
  margin-top: 8px;
  font-size: 12px;
  color: var(--text-color-2);
}

.progress-section {
  margin-top: 24px;
}

.progress-info {
  margin-top: 16px;
  text-align: center;
}

.progress-info p {
  margin: 4px 0;
  color: var(--text-color-base);
}

.detail-list {
  margin-top: 16px;
}

:deep(.ant-card) {
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

:deep(.ant-btn-primary) {
  background: var(--primary-color);
  border-color: var(--primary-color);
}

:deep(.ant-btn-primary:hover) {
  background: var(--primary-color-hover);
  border-color: var(--primary-color-hover);
}

:deep(.ant-progress-success-bg) {
  background: linear-gradient(90deg, #108ee9, #87d068);
}
</style>
