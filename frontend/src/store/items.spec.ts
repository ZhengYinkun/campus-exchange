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
    condition: '九成新', owner: '甲', contact: '微信', image: '', favorite: true,
    status: '在售', created_at: '2026-12-24T00:00:00Z',
  },
  {
    id: 2, title: '键盘', description: '红轴', category: '数码电子', price: 120,
    condition: '九成新', owner: '乙', contact: '留言', image: '', favorite: false,
    status: '在售', created_at: '2026-12-24T01:00:00Z',
  },
]

describe('item store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('fetchItems 加载列表并计算统计值', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    expect(store.items).toHaveLength(2)
    expect(store.favoriteCount).toBe(1)
    expect(store.avgPrice).toBe(69)
    expect(api.listItems).toHaveBeenCalledWith('', undefined)
  })

  it('设置关键词和分类后带参请求', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const store = useItemStore()
    store.setKeyword('教材')
    store.setCategory('教材书籍')
    await store.fetchItems()
    expect(api.listItems).toHaveBeenCalledWith('教材', '教材书籍')
  })

  it('fetchItems 捕获错误写入 error', async () => {
    vi.mocked(api.listItems).mockRejectedValue(new Error('网络错误'))
    const store = useItemStore()
    await store.fetchItems()
    expect(store.error).toBe('网络错误')
    expect(store.loading).toBe(false)
  })

  it('toggleFavorite 更新对应物品', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const store = useItemStore()
    await store.fetchItems()
    vi.mocked(api.toggleFavorite).mockResolvedValue({ ...sample[1], favorite: true })
    await store.toggleFavorite(2)
    expect(store.items[1].favorite).toBe(true)
  })

  it('空列表时平均价格为 0', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const store = useItemStore()
    await store.fetchItems()
    expect(store.avgPrice).toBe(0)
    expect(store.favoriteCount).toBe(0)
  })
})
