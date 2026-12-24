/** 物品列表状态：搜索词、分类、列表与加载态。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../api'
import type { Item } from '../types'

export const useItemStore = defineStore('items', () => {
  const items = ref<Item[]>([])
  const keyword = ref('')
  const category = ref('')
  const loading = ref(false)
  const error = ref('')

  const favoriteCount = computed(() => items.value.filter((i) => i.favorite).length)
  const avgPrice = computed(() => {
    if (items.value.length === 0) return 0
    const sum = items.value.reduce((acc, i) => acc + i.price, 0)
    return Math.round((sum / items.value.length) * 100) / 100
  })

  async function fetchItems() {
    loading.value = true
    error.value = ''
    try {
      items.value = await api.listItems(keyword.value, category.value || undefined)
    } catch (e) {
      error.value = e instanceof Error ? e.message : '加载失败'
    } finally {
      loading.value = false
    }
  }

  function setKeyword(value: string) {
    keyword.value = value
  }

  function setCategory(value: string) {
    category.value = value
  }

  async function toggleFavorite(id: number) {
    const updated = await api.toggleFavorite(id)
    const idx = items.value.findIndex((i) => i.id === id)
    if (idx >= 0) items.value[idx] = updated
  }

  return {
    items,
    keyword,
    category,
    loading,
    error,
    favoriteCount,
    avgPrice,
    fetchItems,
    setKeyword,
    setCategory,
    toggleFavorite,
  }
})
