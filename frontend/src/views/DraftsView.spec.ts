import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import DraftsView from './DraftsView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, listItems: vi.fn(), deleteItem: vi.fn() },
  }
})

const sample = [
  {
    id: 1, title: '高数教材', description: '', category: '教材书籍', price: 0,
    original_price: 0, campus: '东校区', condition: '九成新', owner: '甲', contact: '',
    image: '', favorite: false, views: 0, message_count: 0, status: '草稿', created_at: '2026-12-24T00:00:00Z',
  },
]

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/drafts', component: DraftsView },
      { path: '/login', component: { template: '<div/>' } },
      { path: '/publish', component: { template: '<div/>' } },
    ],
  })
}

describe('我的草稿视图', () => {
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
    router.push('/drafts')
    const wrapper = mount(DraftsView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    expect(router.currentRoute.value.fullPath).toContain('/login')
  })

  it('挂载后渲染草稿卡片', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const router = makeRouter()
    router.push('/drafts')
    const wrapper = mount(DraftsView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    expect(wrapper.text()).toContain('高数教材')
    expect(api.listItems).toHaveBeenCalledWith(expect.objectContaining({ status: '草稿' }))
  })

  it('草稿为空时显示空状态', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const router = makeRouter()
    router.push('/drafts')
    const wrapper = mount(DraftsView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('草稿'))
  })

  it('删除草稿调用删除接口', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    vi.mocked(api.deleteItem).mockResolvedValue(undefined)
    const router = makeRouter()
    router.push('/drafts')
    const wrapper = mount(DraftsView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.vm.$nextTick()
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    await wrapper.findAll('.draft-actions button')[1].trigger('click')
    await vi.waitFor(() => expect(api.deleteItem).toHaveBeenCalledWith(1))
  })
})
