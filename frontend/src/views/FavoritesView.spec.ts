import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import FavoritesView from './FavoritesView.vue'
import { api } from '../api'

vi.mock('../api', () => ({
  api: { listItems: vi.fn(), toggleFavorite: vi.fn() },
}))

const sample = [
  {
    id: 1, title: '高数教材', description: '笔记少', category: '教材书籍', price: 18,
    original_price: 35, campus: '东校区', condition: '九成新', owner: '甲', contact: '微信',
    image: '', favorite: true, views: 3, message_count: 1, status: '在售', created_at: '2026-12-24T00:00:00Z',
  },
  {
    id: 2, title: '机械键盘', description: '红轴', category: '数码电子', price: 120,
    original_price: 199, campus: '北校区', condition: '九成新', owner: '乙', contact: '留言',
    image: '', favorite: false, views: 0, message_count: 0, status: '在售', created_at: '2026-12-24T01:00:00Z',
  },
]

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/favorites', component: FavoritesView },
      { path: '/item/:id', component: { template: '<div/>' } },
    ],
  })
}

describe('我的收藏视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    ;(globalThis as any).ResizeObserver = class {
      observe() {}
      unobserve() {}
      disconnect() {}
    }
  })

  it('挂载后渲染收藏物品卡片', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const router = makeRouter()
    const wrapper = mount(FavoritesView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    expect(wrapper.text()).toContain('高数教材')
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ favorite: true }))
  })

  it('收藏为空时显示空状态', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const router = makeRouter()
    const wrapper = mount(FavoritesView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('暂无收藏的物品'))
  })
})
