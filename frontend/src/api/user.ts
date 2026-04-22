import request from '@/utils/request'

export interface User {
  id: number
  username: string
  email: string
  full_name: string | null
  role: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface LoginParams {
  username: string
  password: string
}

export interface RegisterParams {
  username: string
  email: string
  password: string
  full_name?: string
  role?: string
}

export interface UpdateUserParams {
  email?: string
  full_name?: string
  password?: string
  role?: string
  is_active?: boolean
}

export interface PageResult<T> {
  total: number
  page: number
  page_size: number
  items: T[]
}

/**
 * 用户登录
 */
export function login(data: LoginParams) {
  return request.post<any, { access_token: string; token_type: string; user_info: User }>(
    '/auth/login',
    data
  )
}

/**
 * 用户注册
 */
export function register(data: RegisterParams) {
  return request.post<any, User>('/auth/register', data)
}

/**
 * 获取当前用户信息
 */
export function getCurrentUser() {
  return request.get<any, User>('/auth/me')
}

/**
 * 获取用户列表（管理员）
 */
export function getUserList(params: { page: number; page_size: number; keyword?: string }) {
  return request.get<any, { data: PageResult<User> }>('/users/list', { params })
}

/**
 * 获取用户详情（管理员）
 */
export function getUserDetail(userId: number) {
  return request.get<any, { data: User }>(`/users/${userId}`)
}

/**
 * 创建用户（管理员）
 */
export function createUser(data: RegisterParams) {
  return request.post('/users/', data)
}

/**
 * 更新用户（管理员）
 */
export function updateUser(userId: number, data: UpdateUserParams) {
  return request.put(`/users/${userId}`, data)
}

/**
 * 删除用户（管理员）
 */
export function deleteUser(userId: number) {
  return request.delete(`/users/${userId}`)
}
