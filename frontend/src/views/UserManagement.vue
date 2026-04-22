<template>
  <div class="user-management">
    <a-card :bordered="false">
      <!-- 操作栏 -->
      <div class="action-bar">
        <a-space>
          <a-input-search
            v-model:value="searchKeyword"
            placeholder="搜索用户名、邮箱或姓名"
            style="width: 300px"
            allow-clear
            @search="handleSearch"
          >
            <template #prefix>
              <SearchOutlined />
            </template>
          </a-input-search>
          
          <a-button @click="handleReset">重置</a-button>
          <a-button type="primary" @click="showCreateModal">
            <template #icon><PlusOutlined /></template>
            新增用户
          </a-button>
        </a-space>
      </div>
      
      <!-- 用户列表表格 -->
      <a-table
        :columns="columns"
        :data-source="userList"
        :loading="loading"
        :pagination="pagination"
        row-key="id"
        @change="handleTableChange"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'role'">
            <a-tag :color="record.role === 'admin' ? 'red' : 'blue'">
              {{ record.role === 'admin' ? '管理员' : '普通用户' }}
            </a-tag>
          </template>
          
          <template v-if="column.key === 'is_active'">
            <a-badge
              :status="record.is_active ? 'success' : 'default'"
              :text="record.is_active ? '激活' : '禁用'"
            />
          </template>
          
          <template v-if="column.key === 'action'">
            <a-space>
              <a @click="showEditModal(record)">编辑</a>
              <a-divider type="vertical" />
              <a-popconfirm
                title="确定要删除该用户吗？"
                ok-text="确定"
                cancel-text="取消"
                @confirm="handleDelete(record.id)"
              >
                <a style="color: #ff4d4f">删除</a>
              </a-popconfirm>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>
    
    <!-- 创建/编辑用户模态框 -->
    <a-modal
      v-model:open="modalVisible"
      :title="isEdit ? '编辑用户' : '新增用户'"
      @ok="handleSubmit"
      @cancel="resetForm"
      :confirmLoading="submitLoading"
      width="600px"
    >
      <a-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        layout="vertical"
      >
        <a-form-item label="用户名" name="username" v-if="!isEdit">
          <a-input 
            v-model:value="formData.username" 
            placeholder="请输入用户名"
            :disabled="isEdit"
          />
        </a-form-item>
        
        <a-form-item label="邮箱" name="email">
          <a-input v-model:value="formData.email" placeholder="请输入邮箱" />
        </a-form-item>
        
        <a-form-item label="姓名" name="full_name">
          <a-input v-model:value="formData.full_name" placeholder="请输入姓名（可选）" />
        </a-form-item>
        
        <a-form-item label="密码" name="password" v-if="!isEdit">
          <a-input-password v-model:value="formData.password" placeholder="请输入密码（至少6位）" />
        </a-form-item>
        
        <a-form-item label="新密码" name="password" v-if="isEdit">
          <a-input-password v-model:value="formData.password" placeholder="留空则不修改密码" />
        </a-form-item>
        
        <a-form-item label="角色" name="role">
          <a-radio-group v-model:value="formData.role">
            <a-radio value="user">普通用户</a-radio>
            <a-radio value="admin">管理员</a-radio>
          </a-radio-group>
        </a-form-item>
        
        <a-form-item label="状态" name="is_active" v-if="isEdit">
          <a-switch
            v-model:checked="formData.is_active"
            checked-children="激活"
            un-checked-children="禁用"
          />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { SearchOutlined, PlusOutlined } from '@ant-design/icons-vue'
import type { Rule } from 'ant-design-vue/es/form'
import { getUserList, createUser, updateUser, deleteUser, type User } from '@/api/user'

const loading = ref(false)
const submitLoading = ref(false)
const searchKeyword = ref('')
const userList = ref<User[]>([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 模态框相关
const modalVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const formData = reactive({
  id: 0,
  username: '',
  email: '',
  full_name: '',
  password: '',
  role: 'user',
  is_active: true
})

const columns = [
  {
    title: 'ID',
    dataIndex: 'id',
    key: 'id',
    width: 80
  },
  {
    title: '用户名',
    dataIndex: 'username',
    key: 'username',
    width: 150
  },
  {
    title: '邮箱',
    dataIndex: 'email',
    key: 'email',
    width: 200
  },
  {
    title: '姓名',
    dataIndex: 'full_name',
    key: 'full_name',
    width: 150
  },
  {
    title: '角色',
    dataIndex: 'role',
    key: 'role',
    width: 120
  },
  {
    title: '状态',
    dataIndex: 'is_active',
    key: 'is_active',
    width: 100
  },
  {
    title: '创建时间',
    dataIndex: 'created_at',
    key: 'created_at',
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

const validatePass = (_rule: Rule, value: string) => {
  if (!isEdit.value && !value) {
    return Promise.reject('请输入密码')
  }
  if (value && value.length < 6) {
    return Promise.reject('密码长度至少6位')
  }
  return Promise.resolve()
}

const formRules: Record<string, Rule[]> = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在3-50个字符之间', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { validator: validatePass, trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

// 加载用户列表
const loadUserList = async () => {
  loading.value = true
  try {
    const result = await getUserList({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value || undefined
    })
    
    userList.value = result.data.items
    total.value = result.data.total
  } catch (error) {
    message.error('加载用户列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  currentPage.value = 1
  loadUserList()
}

// 重置
const handleReset = () => {
  searchKeyword.value = ''
  currentPage.value = 1
  loadUserList()
}

// 表格变化
const handleTableChange = (pag: any) => {
  currentPage.value = pag.current
  pageSize.value = pag.pageSize
  loadUserList()
}

// 显示创建模态框
const showCreateModal = () => {
  isEdit.value = false
  resetForm()
  modalVisible.value = true
}

// 显示编辑模态框
const showEditModal = (user: User) => {
  isEdit.value = true
  formData.id = user.id
  formData.username = user.username
  formData.email = user.email
  formData.full_name = user.full_name || ''
  formData.password = ''
  formData.role = user.role
  formData.is_active = user.is_active
  modalVisible.value = true
}

// 重置表单
const resetForm = () => {
  formData.id = 0
  formData.username = ''
  formData.email = ''
  formData.full_name = ''
  formData.password = ''
  formData.role = 'user'
  formData.is_active = true
  formRef.value?.clearValidate()
}

// 提交表单
const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    
    submitLoading.value = true
    
    if (isEdit.value) {
      // 更新用户
      await updateUser(formData.id, {
        email: formData.email,
        full_name: formData.full_name || undefined,
        password: formData.password || undefined,
        role: formData.role,
        is_active: formData.is_active
      })
      message.success('用户更新成功')
    } else {
      // 创建用户
      await createUser({
        username: formData.username,
        email: formData.email,
        password: formData.password,
        full_name: formData.full_name || undefined,
        role: formData.role
      })
      message.success('用户创建成功')
    }
    
    modalVisible.value = false
    resetForm()
    loadUserList()
  } catch (error: any) {
    console.error('提交失败:', error)
  } finally {
    submitLoading.value = false
  }
}

// 删除用户
const handleDelete = async (userId: number) => {
  try {
    await deleteUser(userId)
    message.success('用户删除成功')
    loadUserList()
  } catch (error) {
    message.error('删除用户失败')
  }
}

onMounted(() => {
  loadUserList()
})
</script>

<style scoped>
.user-management {
  width: 100%;
}

.action-bar {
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

:deep(.ant-tag-red) {
  background: #fee2e2;
  color: #dc2626;
  border-color: #fecaca;
}

:deep(.ant-tag-blue) {
  background: #dbeafe;
  color: #2563eb;
  border-color: #bfdbfe;
}

:deep(.ant-modal-header) {
  border-bottom: 2px solid var(--border-color);
}

:deep(.ant-form-item-label > label) {
  color: var(--text-color-base);
  font-weight: 500;
}
</style>
