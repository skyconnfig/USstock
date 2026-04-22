import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import { message } from 'ant-design-vue'

const service: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    // 从localStorage获取token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response: AxiosResponse) => {
    const res = response.data
    
    // 如果响应中有code字段，则检查是否为200
    if (res.code !== undefined && res.code !== 200) {
      message.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
    
    return res
  },
  (error) => {
    console.error('响应错误:', error)
    
    // 处理401未授权
    if (error.response?.status === 401) {
      message.error('用户名或密码错误')
      return Promise.reject(error)
    }
    
    // 处理403权限不足
    if (error.response?.status === 403) {
      message.error('权限不足')
      return Promise.reject(error)
    }
    
    message.error(error.response?.data?.detail || error.message || '网络错误')
    return Promise.reject(error)
  }
)

export default service
