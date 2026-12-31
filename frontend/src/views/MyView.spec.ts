import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import MyView from './MyView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, listItems: vi.fn(), deleteItem: vi.fn(), setItemStatus: vi.fn() },
  }
})

const sample = [
  {
    id: 1, title: '台灯', description: '备用', category: '生活用品', price: 20,
    original_price: 40, campus: '东校区', condition: '八成新', owner: '丙', contact: '留言',
    image: '', favorite: false, views: 2, message_count: 0, status: '在售', created_at: '2026-12-24T00:00:00Z',
  },
]

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/my', component: MyView },
      { path: '/login', component: { template: '<div/>' } },
      { path: '/publish', component: { template: '<div/>' } },
      { path: '/item/:id', component: { template: '<div/>' } },
    ],
  })
}

describe('我的发布视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.setItem('ce_token', 'tok-9')
    localStorage.setItem('ce_user', '丙')
    vi.clearAllMocks()
  })

  it('登录后渲染本人发布的物品', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    const router = makeRouter()
    const wrapper = mount(MyView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('台灯'))
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ owner: '丙' }))
  })

  it('删除物品调用删除接口', async () => {
    vi.mocked(api.listItems).mockResolvedValue(sample)
    vi.mocked(api.deleteItem).mockResolvedValue(undefined)
    vi.stubGlobal('confirm', () => true)
    const router = makeRouter()
    const wrapper = mount(MyView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('台灯'))
    const delBtn = wrapper.findAll('.my-actions .action-chip').find((b) => b.text().includes('删除'))
    await delBtn!.trigger('click')
    await vi.waitFor(() => expect(api.deleteItem).toHaveBeenCalledWith(1))
  })

  it('无发布时显示空状态并跳转发布页', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const router = makeRouter()
    const wrapper = mount(MyView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('还没有发布物品'))
    await wrapper.find('.empty-card').trigger('click')
    await vi.waitFor(() => expect(router.currentRoute.value.fullPath).toBe('/publish'))
  })
})
