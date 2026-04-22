<template>
  <div class="login-container">
    <!-- 左侧品牌展示区 -->
    <div class="login-left">
      <div class="brand-section">
        <div class="brand-content">
          <h1 class="brand-title">股票数据分析系统</h1>
          <p class="brand-subtitle">Stock Analysis System</p>
          <div class="brand-features">
            <div class="feature-item">
              <div class="feature-icon">📊</div>
              <div class="feature-text">
                <h3>实时数据</h3>
                <p>获取最新美股行情</p>
              </div>
            </div>
            <div class="feature-item">
              <div class="feature-icon">📈</div>
              <div class="feature-text">
                <h3>K线分析</h3>
                <p>专业技术图表展示</p>
              </div>
            </div>
            <div class="feature-item">
              <div class="feature-icon">⚡</div>
              <div class="feature-text">
                <h3>智能缓存</h3>
                <p>Redis加速访问</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧登录表单区 -->
    <div class="login-right">
      <div class="login-box">
        <div class="login-header">
          <h2>欢迎登录</h2>
          <p>请输入您的账号信息</p>
        </div>
        
        <a-form
          :model="formState"
          @finish="handleLogin"
          autocomplete="off"
          size="large"
        >
          <a-form-item
            name="username"
            :rules="[{ required: true, message: '请输入用户名' }]"
          >
            <a-input
              v-model:value="formState.username"
              placeholder="用户名"
            >
              <template #prefix>
                <UserOutlined style="color: var(--text-color-2)" />
              </template>
            </a-input>
          </a-form-item>
          
          <a-form-item
            name="password"
            :rules="[{ required: true, message: '请输入密码' }]"
          >
            <a-input-password
              v-model:value="formState.password"
              placeholder="密码"
            >
              <template #prefix>
                <LockOutlined style="color: var(--text-color-2)" />
              </template>
            </a-input-password>
          </a-form-item>
          
          <a-form-item>
            <a-button
              type="primary"
              html-type="submit"
              :loading="loading"
              block
              class="login-button"
            >
              登录
            </a-button>
          </a-form-item>
          
          <div class="register-link">
            还没有账号？
            <a @click="showRegisterModal">立即注册</a>
          </div>
        </a-form>
      </div>
    </div>
    
    <!-- 注册模态框 -->
    <a-modal
      v-model:open="registerVisible"
      title="用户注册"
      @ok="handleRegister"
      @cancel="resetRegisterForm"
      :confirmLoading="registerLoading"
      width="500px"
    >
      <a-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        layout="vertical"
      >
        <a-form-item label="用户名" name="username">
          <a-input v-model:value="registerForm.username" placeholder="请输入用户名（3-50个字符）" />
        </a-form-item>
        
        <a-form-item label="邮箱" name="email">
          <a-input v-model:value="registerForm.email" placeholder="请输入邮箱" />
        </a-form-item>
        
        <a-form-item label="姓名" name="full_name">
          <a-input v-model:value="registerForm.full_name" placeholder="请输入姓名（可选）" />
        </a-form-item>
        
        <a-form-item label="密码" name="password">
          <a-input-password v-model:value="registerForm.password" placeholder="请输入密码（至少6位）" />
        </a-form-item>
        
        <a-form-item label="确认密码" name="confirmPassword">
          <a-input-password v-model:value="registerForm.confirmPassword" placeholder="请再次输入密码" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { UserOutlined, LockOutlined } from '@ant-design/icons-vue'
import { message } from 'ant-design-vue'
import type { Rule } from 'ant-design-vue/es/form'
import { useUserStore } from '@/stores/user'
import { register as registerApi } from '@/api/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const formState = reactive({
  username: '',
  password: ''
})

// 注册相关
const registerVisible = ref(false)
const registerLoading = ref(false)
const registerFormRef = ref()
const registerForm = reactive({
  username: '',
  email: '',
  full_name: '',
  password: '',
  confirmPassword: ''
})

const validatePass2 = (_rule: Rule, value: string) => {
  if (value === '') {
    return Promise.reject('请再次输入密码')
  } else if (value !== registerForm.password) {
    return Promise.reject('两次输入的密码不一致')
  }
  return Promise.resolve()
}

const registerRules: Record<string, Rule[]> = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在3-50个字符之间', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validatePass2, trigger: 'blur' }
  ]
}

// 登录处理
const handleLogin = async () => {
  loading.value = true
  
  try {
    const success = await userStore.login(formState.username, formState.password)
    
    if (success) {
      // 跳转到重定向页面或首页
      const redirect = route.query.redirect as string || '/stocks'
      router.push(redirect)
    }
  } catch (error) {
    console.error('登录错误:', error)
  } finally {
    loading.value = false
  }
}

// 显示注册模态框
const showRegisterModal = () => {
  registerVisible.value = true
}

// 重置注册表单
const resetRegisterForm = () => {
  registerForm.username = ''
  registerForm.email = ''
  registerForm.full_name = ''
  registerForm.password = ''
  registerForm.confirmPassword = ''
  registerFormRef.value?.clearValidate()
}

// 注册处理
const handleRegister = async () => {
  try {
    await registerFormRef.value?.validate()
    
    registerLoading.value = true
    
    const result = await registerApi({
      username: registerForm.username,
      email: registerForm.email,
      password: registerForm.password,
      full_name: registerForm.full_name || undefined
    })
    
    message.success('注册成功，请登录')
    registerVisible.value = false
    resetRegisterForm()
    
    // 自动填充用户名
    formState.username = registerForm.username
  } catch (error: any) {
    console.error('注册错误:', error)
  } finally {
    registerLoading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  min-height: 100vh;
  background: #ffffff;
}

/* 左侧品牌展示区 */
.login-left {
  flex: 1;
  background: linear-gradient(135deg, var(--primary-color) 0%, #374151 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px;
  position: relative;
  overflow: hidden;
}

.login-left::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
  animation: pulse 15s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
}

.brand-section {
  position: relative;
  z-index: 1;
  max-width: 500px;
}

.brand-content {
  color: white;
}

.brand-title {
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 16px 0;
  letter-spacing: -0.5px;
}

.brand-subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin: 0 0 60px 0;
  font-weight: 300;
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.feature-item {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  padding: 24px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s ease;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.15);
  transform: translateX(10px);
}

.feature-icon {
  font-size: 36px;
  flex-shrink: 0;
}

.feature-text h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 8px 0;
}

.feature-text p {
  font-size: 14px;
  opacity: 0.85;
  margin: 0;
  line-height: 1.5;
}

/* 右侧登录表单区 */
.login-right {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  background: #ffffff;
}

.login-box {
  width: 100%;
  max-width: 420px;
  padding: 40px;
}

.login-header {
  margin-bottom: 40px;
}

.login-header h2 {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-color-base);
  margin: 0 0 8px 0;
}

.login-header p {
  font-size: 15px;
  color: var(--text-color-2);
  margin: 0;
}

:deep(.ant-input-affix-wrapper),
:deep(.ant-input-password) {
  padding: 12px 16px;
  border-color: var(--border-color);
  transition: all 0.3s ease;
}

:deep(.ant-input-affix-wrapper:hover),
:deep(.ant-input-password:hover) {
  border-color: var(--primary-color-hover);
}

:deep(.ant-input-affix-wrapper-focused),
:deep(.ant-input-password-focused) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(17, 24, 39, 0.1);
}

.login-button {
  height: 48px;
  font-size: 16px;
  font-weight: 600;
  background: var(--primary-color);
  border-color: var(--primary-color);
  margin-top: 8px;
  transition: all 0.3s ease;
}

.login-button:hover {
  background: var(--primary-color-hover);
  border-color: var(--primary-color-hover);
}

.register-link {
  text-align: center;
  margin-top: 24px;
  color: var(--text-color-2);
  font-size: 14px;
}

.register-link a {
  color: var(--primary-color);
  cursor: pointer;
  font-weight: 500;
  margin-left: 4px;
}

.register-link a:hover {
  color: var(--primary-color-hover);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .login-left {
    display: none;
  }
  
  .login-right {
    flex: 1;
  }
}

@media (max-width: 768px) {
  .login-right {
    padding: 20px;
  }
  
  .login-box {
    padding: 30px 20px;
  }
  
  .login-header h2 {
    font-size: 28px;
  }
}
</style>
