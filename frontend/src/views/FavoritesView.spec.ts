import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import FavoritesView from './FavoritesView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, listItems: vi.fn(), toggleFavorite: vi.fn() },
  }
})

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
      { path: '/', component: { template: '<div/>' } },
      { path: '/login', component: { template: '<div/>' } },
      { path: '/publish', component: { template: '<div/>' } },
      { path: '/item/:id', component: { template: '<div/>' } },
    ],
  })
}

describe('我的收藏视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    localStorage.setItem('ce_token', 'tok-1')
    localStorage.setItem('ce_user', '甲')
    vi.clearAllMocks()
    ;(globalThis as any).ResizeObserver = class {
      observe() {}
      unobserve() {}
      disconnect() {}
    }
  })

  it('未登录时跳转登录页', async () => {
    localStorage.clear()
    const router = makeRouter()
    router.push('/favorites')
    const wrapper = mount(FavoritesView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    expect(router.currentRoute.value.fullPath).toContain('/login')
  })

  it('挂载后渲染收藏物品卡片', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const router = makeRouter()
    router.push('/favorites')
    const wrapper = mount(FavoritesView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    expect(wrapper.text()).toContain('高数教材')
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ favorite: true }))
  })

  it('收藏为空时显示空状态并可跳转首页', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const router = makeRouter()
    router.push('/favorites')
    const wrapper = mount(FavoritesView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('还没有收藏的物品'))
    await wrapper.find('.empty-card').trigger('click')
    await vi.waitFor(() => expect(router.currentRoute.value.fullPath).toBe('/'))
  })
})
