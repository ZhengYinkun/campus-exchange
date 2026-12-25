/** 物品列表状态：搜索词、分类、校区、列表与加载态。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../api'
import { CAMPUSES } from '../types'
import type { Item } from '../types'

export const useItemStore = defineStore('items', () => {
  const items = ref<Item[]>([])
  const keyword = ref('')
  const category = ref('')
  const campus = ref('')
  const loading = ref(false)
  const error = ref('')

  const favoriteCount = computed(() => items.value.filter((i) => i.favorite).length)

  const filteredItems = computed(() => {
    return items.value.filter((i) => {
      const matchKeyword =
        !keyword.value ||
        i.title.includes(keyword.value) ||
        i.description.includes(keyword.value)
      const matchCategory = !category.value || i.category === category.value
      const matchCampus = !campus.value || i.campus === campus.value
      return matchKeyword && matchCategory && matchCampus
    })
  })

  const campusCounts = computed(() => {
    const counts: Record<string, number> = {}
    for (const c of CAMPUSES) {
      counts[c] = items.value.filter((i) => i.campus === c).length
    }
    return counts
  })

  async function fetchItems() {
    loading.value = true
    error.value = ''
    try {
      items.value = await api.listItems()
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

  function setCampus(value: string) {
    campus.value = value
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
    campus,
    loading,
    error,
    filteredItems,
    favoriteCount,
    campusCounts,
    fetchItems,
    setKeyword,
    setCategory,
    setCampus,
    toggleFavorite,
  }
})
