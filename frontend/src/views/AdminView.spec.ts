import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import AdminView from './AdminView.vue'
import { api } from '../api'
import { useAuthStore } from '../store/auth'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: {
      ...actual.api,
      statistics: vi.fn(),
      adminItems: vi.fn(),
      adminUsers: vi.fn(),
      adminSetStatus: vi.fn(),
      adminDeleteItem: vi.fn(),
      adminReports: vi.fn(),
      auditLogs: vi.fn(),
      adminSetUserStatus: vi.fn(),
      adminResetPassword: vi.fn(),
      adminUserItems: vi.fn(),
      resolveReport: vi.fn(),
    },
  }
})

const stats = {
  overview: { items_total: 1, on_sale: 1, favorites_total: 0, messages_total: 0, users_total: 2 },
  category_distribution: [],
  campus_distribution: [],
  daily_published: [],
  top_items: [],
}

const adminItem = {
  id: 1, title: '闲置台灯', description: '备用', category: '生活用品', price: 15,
  original_price: 30, campus: '东校区', condition: '八成新', owner: '甲', contact: '留言',
  image: '', favorite: false, views: 3, message_count: 0, status: '在售', created_at: '2026-12-28T00:00:00Z',
}

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', component: AdminView },
      { path: '/', component: { template: '<div/>' } },
      { path: '/login', component: { template: '<div/>' } },
    ],
  })
}

describe('后台管理视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    localStorage.setItem('ce_token', 'tok-admin')
    localStorage.setItem('ce_user', 'admin')
    vi.clearAllMocks()
    vi.mocked(api.adminReports).mockResolvedValue([])
    vi.mocked(api.auditLogs).mockResolvedValue([])
  })

  it('管理员进入后渲染物品管理与用户列表', async () => {
    const auth = useAuthStore()
    auth.applyProfile({ username: 'admin', nickname: '管理员', role: 'admin' })
    vi.mocked(api.statistics).mockResolvedValue(stats)
    vi.mocked(api.adminItems).mockResolvedValue([adminItem])
    vi.mocked(api.adminUsers).mockResolvedValue([
      { id: 1, username: 'admin', nickname: '管理员', role: 'admin', items_count: 1 },
      { id: 2, username: '甲', nickname: '甲', role: 'user', items_count: 1 },
    ])
    const router = makeRouter()
    const wrapper = mount(AdminView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('物品管理'))
    expect(wrapper.text()).toContain('闲置台灯')
    expect(wrapper.text()).toContain('用户列表')
    expect(wrapper.text()).toContain('甲')
  })

  it('非管理员访问跳回首页', async () => {
    const auth = useAuthStore()
    auth.applyProfile({ username: 'plain', nickname: '普通', role: 'user' })
    vi.mocked(api.statistics).mockResolvedValue(stats)
    const router = makeRouter()
    const wrapper = mount(AdminView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(router.currentRoute.value.fullPath).toBe('/'))
    expect(wrapper.text()).not.toContain('物品管理')
  })
})
