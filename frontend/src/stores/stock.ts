import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Stock } from '@/api/stock'

export const useStockStore = defineStore('stock', () => {
  // 自选股列表（本地存储）
  const favorites = ref<string[]>([])
  
  // 初始化时从localStorage加载
  const initFavorites = () => {
    const stored = localStorage.getItem('favorite_stocks')
    if (stored) {
      try {
        favorites.value = JSON.parse(stored)
      } catch (e) {
        favorites.value = []
      }
    }
  }
  
  initFavorites()
  
  // 添加到自选
  const addFavorite = (ticker: string) => {
    if (!favorites.value.includes(ticker)) {
      favorites.value.push(ticker)
      saveFavorites()
    }
  }
  
  // 从自选移除
  const removeFavorite = (ticker: string) => {
    const index = favorites.value.indexOf(ticker)
    if (index > -1) {
      favorites.value.splice(index, 1)
      saveFavorites()
    }
  }
  
  // 检查是否已自选
  const isFavorite = (ticker: string) => {
    return favorites.value.includes(ticker)
  }
  
  // 保存到localStorage
  const saveFavorites = () => {
    localStorage.setItem('favorite_stocks', JSON.stringify(favorites.value))
  }
  
  return {
    favorites,
    addFavorite,
    removeFavorite,
    isFavorite
  }
})
