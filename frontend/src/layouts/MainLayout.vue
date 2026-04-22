<template>
  <a-layout style="min-height: 100vh">
    <!-- 侧边栏 -->
    <a-layout-sider v-model:collapsed="collapsed" collapsible theme="light">
      <div class="logo">
        <h2 v-if="!collapsed">股票分析</h2>
        <h2 v-else>SA</h2>
      </div>
      <a-menu
        v-model:selectedKeys="selectedKeys"
        mode="inline"
        :items="menuItems"
        @click="handleMenuClick"
      />
    </a-layout-sider>
    
    <a-layout>
      <!-- 顶部导航 -->
      <a-layout-header style="background: #fff; padding: 0 24px">
        <div style="display: flex; justify-content: space-between; align-items: center">
          <a-breadcrumb>
            <a-breadcrumb-item>{{ currentRoute.meta.title }}</a-breadcrumb-item>
          </a-breadcrumb>
          
          <a-space>
            <a-button type="primary" @click="handleRefresh">
              <template #icon><ReloadOutlined /></template>
              刷新数据
            </a-button>
            
            <a-dropdown v-if="userStore.userInfo">
              <a class="ant-dropdown-link" @click.prevent>
                <UserOutlined />
                {{ userStore.userInfo.username }}
                <DownOutlined />
              </a>
              <template #overlay>
                <a-menu>
                  <a-menu-item v-if="userStore.userInfo.role === 'admin'" @click="goToUsers">
                    <TeamOutlined />
                    用户管理
                  </a-menu-item>
                  <a-menu-divider />
                  <a-menu-item @click="handleLogout">
                    <LogoutOutlined />
                    退出登录
                  </a-menu-item>
                </a-menu>
              </template>
            </a-dropdown>
          </a-space>
        </div>
      </a-layout-header>
      
      <!-- 主要内容区 -->
      <a-layout-content style="margin: 16px">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </a-layout-content>
    </a-layout>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ReloadOutlined, UserOutlined, DownOutlined, TeamOutlined, LogoutOutlined } from '@ant-design/icons-vue'
import type { MenuProps } from 'ant-design-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const collapsed = ref(false)
const selectedKeys = ref<string[]>(['stocks'])

const currentRoute = computed(() => route)

const menuItems = computed<MenuProps['items']>(() => [
  {
    key: 'stocks',
    icon: () => '📊',
    label: '股票列表',
    title: '股票列表'
  },
  {
    key: 'download',
    icon: () => '⬇️',
    label: '数据下载',
    title: '数据下载'
  },
  userStore.userInfo?.role === 'admin' ? {
    key: 'users',
    icon: () => '👥',
    label: '用户管理',
    title: '用户管理'
  } : null
].filter(Boolean))

const handleMenuClick = ({ key }: { key: string }) => {
  if (key === 'stocks') {
    router.push('/stocks')
  } else if (key === 'download') {
    router.push('/download')
  } else if (key === 'users') {
    router.push('/users')
  }
}

const handleRefresh = () => {
  window.location.reload()
}

const goToUsers = () => {
  router.push('/users')
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--primary-color);
  color: white;
  margin: 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.logo h2 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

:deep(.ant-menu) {
  border-right: none;
}

:deep(.ant-menu-item) {
  margin: 4px 8px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

:deep(.ant-menu-item:hover) {
  background: #f3f4f6 !important;
}

:deep(.ant-menu-item-selected) {
  background: var(--primary-color) !important;
  color: white !important;
}

:deep(.ant-layout-header) {
  border-bottom: 1px solid var(--border-color);
}

.ant-dropdown-link {
  color: var(--text-color-base);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.ant-dropdown-link:hover {
  background: #f3f4f6;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
