/** 物品列表状态：搜索词、分类、校区、排序、价格区间、列表与加载态。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../api'
import { CAMPUSES } from '../types'
import type { Item } from '../types'

export const useItemStore = defineStore('items', () => {
  const items = ref<Item[]>([])
  const myItems = ref<Item[]>([])
  const favoriteItems = ref<Item[]>([])
  const draftItems = ref<Item[]>([])
  const keyword = ref('')
  const category = ref('')
  const campus = ref('')
  const sort = ref('latest')
  const minPrice = ref<number | ''>('')
  const maxPrice = ref<number | ''>('')
  const loading = ref(false)
  const error = ref('')
  const resetTick = ref(0)

  // 看板收藏数取当前用户收藏列表，列表筛选不影响看板统计。
  const favoriteCount = computed(() => favoriteItems.value.length)

  function matchFilters(i: Item) {
    const matchKeyword =
      !keyword.value ||
      i.title.includes(keyword.value) ||
      i.description.includes(keyword.value)
    const matchCategory = !category.value || i.category === category.value
    const matchCampus = !campus.value || i.campus === campus.value
    const matchMin = minPrice.value === '' || i.price >= Number(minPrice.value)
    const matchMax = maxPrice.value === '' || i.price <= Number(maxPrice.value)
    return matchKeyword && matchCategory && matchCampus && matchMin && matchMax
  }

  const filteredItems = computed(() => items.value.filter(matchFilters))

  const filteredFavorites = computed(() => favoriteItems.value.filter(matchFilters))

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
      // 列表始终拉取全量物品，筛选在前端本地完成，保证看板统计基于全量数据。
      items.value = await api.listItems({ sort: sort.value })
    } catch (e) {
      error.value = e instanceof Error ? e.message : '加载失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchMyItems(owner: string) {
    loading.value = true
    error.value = ''
    try {
      myItems.value = await api.listItems({ owner, sort: 'latest' })
    } catch (e) {
      error.value = e instanceof Error ? e.message : '加载失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchFavorites() {
    loading.value = true
    error.value = ''
    try {
      favoriteItems.value = await api.listItems({
        favorite: true,
        sort: sort.value,
      })
    } catch (e) {
      error.value = e instanceof Error ? e.message : '加载失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchDrafts() {
    loading.value = true
    error.value = ''
    try {
      draftItems.value = await api.listItems({ status: '草稿', sort: 'latest' })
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

  function setSort(value: string) {
    sort.value = value
  }

  function setPriceRange(min: number | '', max: number | '') {
    minPrice.value = min
    maxPrice.value = max
  }

  function resetFilters() {
    keyword.value = ''
    category.value = ''
    campus.value = ''
    sort.value = 'latest'
    minPrice.value = ''
    maxPrice.value = ''
    resetTick.value++
  }

  async function toggleFavorite(id: number) {
    const updated = await api.toggleFavorite(id)
    const idx = items.value.findIndex((i) => i.id === id)
    if (idx >= 0) items.value[idx] = updated
    if (updated.favorite) {
      if (!favoriteItems.value.some((i) => i.id === id)) {
        favoriteItems.value = [...favoriteItems.value, updated]
      }
    } else {
      favoriteItems.value = favoriteItems.value.filter((i) => i.id !== id)
    }
    return updated
  }

  function removeLocalItem(id: number) {
    myItems.value = myItems.value.filter((i) => i.id !== id)
    items.value = items.value.filter((i) => i.id !== id)
    favoriteItems.value = favoriteItems.value.filter((i) => i.id !== id)
    draftItems.value = draftItems.value.filter((i) => i.id !== id)
  }

  return {
    items,
    myItems,
    favoriteItems,
    draftItems,
    keyword,
    category,
    campus,
    sort,
    minPrice,
    maxPrice,
    loading,
    error,
    resetTick,
    filteredItems,
    filteredFavorites,
    favoriteCount,
    campusCounts,
    fetchItems,
    fetchMyItems,
    fetchFavorites,
    fetchDrafts,
    setKeyword,
    setCategory,
    setCampus,
    setSort,
    setPriceRange,
    resetFilters,
    toggleFavorite,
    removeLocalItem,
  }
})
