import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, getCurrentUser, type User } from '@/api/user'
import { message } from 'ant-design-vue'

export const useUserStore = defineStore('user', () => {
  // 用户状态
  const userInfo = ref<User | null>(null)
  const token = ref<string | null>(null)
  const isAuthenticated = computed(() => !!token.value)

  // 登录
  const login = async (username: string, password: string) => {
    try {
      const response = await loginApi({ username, password })
      
      // 保存token和用户信息
      token.value = response.access_token
      userInfo.value = response.user_info
      
      // 保存到localStorage
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user_info', JSON.stringify(response.user_info))
      
      message.success('登录成功')
      return true
    } catch (error: any) {
      message.error(error.response?.data?.detail || '登录失败')
      return false
    }
  }

  // 登出
  const logout = () => {
    token.value = null
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user_info')
    message.success('已退出登录')
  }

  // 检查登录状态
  const checkAuthStatus = () => {
    const savedToken = localStorage.getItem('token')
    const savedUserInfo = localStorage.getItem('user_info')
    
    if (savedToken && savedUserInfo) {
      token.value = savedToken
      try {
        userInfo.value = JSON.parse(savedUserInfo)
      } catch {
        // 如果解析失败，清除存储
        localStorage.removeItem('token')
        localStorage.removeItem('user_info')
      }
    }
  }

  // 初始化时检查认证状态
  checkAuthStatus()

  // 获取当前用户信息
  const fetchCurrentUser = async () => {
    if (!token.value) return null
    
    try {
      const user = await getCurrentUser()
      userInfo.value = user
      localStorage.setItem('user_info', JSON.stringify(user))
      return user
    } catch (error) {
      console.error('获取用户信息失败:', error)
      logout()
      return null
    }
  }

  return {
    userInfo,
    token,
    isAuthenticated,
    login,
    logout,
    fetchCurrentUser
  }
})
