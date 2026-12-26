import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useItemStore } from './items'
import { api } from '../api'

vi.mock('../api', () => ({
  api: {
    listItems: vi.fn(),
    toggleFavorite: vi.fn(),
  },
}))

const sample = [
  {
    id: 1, title: '教材', description: '高数', category: '教材书籍', price: 18,
    original_price: 35, campus: '东校区', condition: '九成新', owner: '甲', contact: '微信',
    image: '', favorite: true, views: 3, message_count: 1, status: '在售', created_at: '2026-12-24T00:00:00Z',
  },
  {
    id: 2, title: '键盘', description: '红轴', category: '数码电子', price: 120,
    original_price: 199, campus: '北校区', condition: '九成新', owner: '乙', contact: '留言',
    image: '', favorite: false, views: 0, message_count: 0, status: '在售', created_at: '2026-12-24T01:00:00Z',
  },
]

describe('item store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('fetchItems 加载列表并计算校区计数', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    expect(store.items).toHaveLength(2)
    expect(store.favoriteCount).toBe(0)
    expect(store.campusCounts['东校区']).toBe(1)
    expect(store.campusCounts['北校区']).toBe(1)
    expect(store.campusCounts['白云校区']).toBe(0)
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ sort: 'latest' }))
  })

  it('关键词、分类、校区可组合过滤', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    store.setCategory('数码电子')
    store.setCampus('北校区')
    expect(store.filteredItems).toHaveLength(1)
    store.setCampus('东校区')
    expect(store.filteredItems).toHaveLength(0)
  })

  it('fetchMyItems 按发布者拉取我的发布', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const store = useItemStore()
    await store.fetchMyItems('甲')
    expect(store.myItems).toHaveLength(1)
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ owner: '甲' }))
  })

  it('fetchFavorites 按收藏状态拉取收藏物品', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const store = useItemStore()
    await store.fetchFavorites()
    expect(store.favoriteItems).toHaveLength(1)
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ favorite: true }))
  })

  it('fetchItems 捕获错误写入 error', async () => {
    vi.mocked(api.listItems).mockRejectedValue(new Error('网络错误'))
    const store = useItemStore()
    await store.fetchItems()
    expect(store.error).toBe('网络错误')
    expect(store.loading).toBe(false)
  })

  it('toggleFavorite 更新对应物品并同步收藏列表', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    vi.mocked(api.toggleFavorite).mockResolvedValue({ ...sample[1], favorite: true })
    await store.toggleFavorite(2)
    expect(store.items[1].favorite).toBe(true)
    expect(store.favoriteItems).toHaveLength(1)
    expect(store.favoriteCount).toBe(1)
  })

  it('空列表时收藏数与校区计数均为 0', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const store = useItemStore()
    await store.fetchItems()
    expect(store.favoriteCount).toBe(0)
    expect(Object.values(store.campusCounts).every((n) => n === 0)).toBe(true)
  })

  it('resetFilters 清空搜索、分类、校区、排序与价格区间', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    store.keyword = '键盘'
    store.category = '数码电子'
    store.campus = '北校区'
    store.sort = 'views'
    store.setPriceRange(10, 100)
    store.resetFilters()
    expect(store.keyword).toBe('')
    expect(store.category).toBe('')
    expect(store.campus).toBe('')
    expect(store.sort).toBe('latest')
    expect(store.minPrice).toBe('')
    expect(store.maxPrice).toBe('')
  })
})
