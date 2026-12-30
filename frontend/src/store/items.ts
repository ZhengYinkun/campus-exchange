/** 物品列表状态：搜索词、分类、校区、排序、价格区间、列表与加载态。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../api'
import { CAMPUSES } from '../types'
import type { AdminUser, AuditLog, HomeStats, Item, Message, Report, Statistics } from '../types'

export const useItemStore = defineStore('items', () => {
  const items = ref<Item[]>([])
  const myItems = ref<Item[]>([])
  const favoriteItems = ref<Item[]>([])
  const draftItems = ref<Item[]>([])
  const historyItems = ref<Item[]>([])
  const adminItems = ref<Item[]>([])
  const adminUsers = ref<AdminUser[]>([])
  const statistics = ref<Statistics | null>(null)
  const reports = ref<Report[]>([])
  const auditLogs = ref<AuditLog[]>([])
  const inboxMessages = ref<Message[]>([])
  const keyword = ref('')
  const category = ref('')
  const campus = ref('')
  const sort = ref('latest')
  const minPrice = ref<number | ''>('')
  const maxPrice = ref<number | ''>('')
  const itemsLoading = ref(false)
  const itemsError = ref('')
  const myLoading = ref(false)
  const myError = ref('')
  const favLoading = ref(false)
  const favError = ref('')
  const draftLoading = ref(false)
  const draftError = ref('')
  const historyLoading = ref(false)
  const historyError = ref('')
  const statsLoading = ref(false)
  const statsError = ref('')
  const error = ref('')
  const resetTick = ref(0)

  const loading = computed(
    () =>
      itemsLoading.value || myLoading.value || favLoading.value ||
      draftLoading.value || historyLoading.value || statsLoading.value,
  )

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

  // 首页看板的全量统计，独立于当前筛选，避免点校区后其他校区数字变 0。
  const homeStats = ref<HomeStats>({ total: 0, campus_counts: {} })

  async function fetchHomeStats() {
    try {
      homeStats.value = await api.homeStats()
    } catch {
      homeStats.value = { total: 0, campus_counts: {} }
    }
  }

  async function fetchItems() {
    itemsLoading.value = true
    itemsError.value = ''
    error.value = ''
    try {
      items.value = await api.listItems({
        keyword: keyword.value,
        category: category.value,
        campus: campus.value,
        minPrice: minPrice.value,
        maxPrice: maxPrice.value,
        sort: sort.value,
      })
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      itemsError.value = msg
      error.value = msg
    } finally {
      itemsLoading.value = false
    }
  }

  async function fetchMyItems(owner: string) {
    myLoading.value = true
    myError.value = ''
    error.value = ''
    try {
      myItems.value = await api.listItems({ owner, sort: 'latest' })
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      myError.value = msg
      error.value = msg
    } finally {
      myLoading.value = false
    }
  }

  async function fetchFavorites() {
    favLoading.value = true
    favError.value = ''
    error.value = ''
    try {
      favoriteItems.value = await api.listItems({
        favorite: true,
        keyword: keyword.value,
        category: category.value,
        campus: campus.value,
        minPrice: minPrice.value,
        maxPrice: maxPrice.value,
        sort: sort.value,
      })
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      favError.value = msg
      error.value = msg
    } finally {
      favLoading.value = false
    }
  }

  async function fetchDrafts() {
    draftLoading.value = true
    draftError.value = ''
    error.value = ''
    try {
      draftItems.value = await api.listItems({ status: '草稿', sort: 'latest' })
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      draftError.value = msg
      error.value = msg
    } finally {
      draftLoading.value = false
    }
  }

  async function fetchHistory() {
    historyLoading.value = true
    historyError.value = ''
    error.value = ''
    try {
      historyItems.value = await api.listHistory()
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      historyError.value = msg
      error.value = msg
    } finally {
      historyLoading.value = false
    }
  }

  async function clearHistory() {
    await api.clearHistory()
    historyItems.value = []
  }

  async function fetchAdminItems() {
    adminItems.value = await api.adminItems()
  }

  async function fetchAdminUsers() {
    adminUsers.value = await api.adminUsers()
  }

  async function fetchReports() {
    reports.value = await api.adminReports()
  }

  async function fetchAuditLogs() {
    auditLogs.value = await api.auditLogs()
  }

  async function fetchInbox() {
    inboxMessages.value = await api.myInbox()
  }

  async function setStatus(id: number, status: string) {
    const updated = await api.setItemStatus(id, status)
    const sync = (list: Item[]) => {
      const idx = list.findIndex((i) => i.id === id)
      if (idx >= 0) list[idx] = updated
    }
    sync(items.value)
    sync(myItems.value)
    sync(draftItems.value)
    sync(adminItems.value)
    return updated
  }

  async function fetchStatistics() {
    statsLoading.value = true
    statsError.value = ''
    error.value = ''
    try {
      statistics.value = await api.statistics()
    } catch (e) {
      const msg = e instanceof Error ? e.message : '加载失败'
      statsError.value = msg
      error.value = msg
    } finally {
      statsLoading.value = false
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
    historyItems.value = historyItems.value.filter((i) => i.id !== id)
    adminItems.value = adminItems.value.filter((i) => i.id !== id)
  }

  return {
    items,
    myItems,
    favoriteItems,
    draftItems,
    historyItems,
    adminItems,
    adminUsers,
    statistics,
    reports,
    auditLogs,
    inboxMessages,
    keyword,
    category,
    campus,
    sort,
    minPrice,
    maxPrice,
    itemsLoading,
    itemsError,
    myLoading,
    myError,
    favLoading,
    favError,
    draftLoading,
    draftError,
    historyLoading,
    historyError,
    statsLoading,
    statsError,
    loading,
    error,
    resetTick,
    filteredItems,
    filteredFavorites,
    favoriteCount,
    campusCounts,
    homeStats,
    fetchItems,
    fetchMyItems,
    fetchFavorites,
    fetchDrafts,
    fetchHistory,
    clearHistory,
    fetchStatistics,
    fetchHomeStats,
    fetchAdminItems,
    fetchAdminUsers,
    fetchReports,
    fetchAuditLogs,
    fetchInbox,
    setStatus,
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
