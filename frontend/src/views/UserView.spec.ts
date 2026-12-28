import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import UserView from './UserView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, listItems: vi.fn() },
  }
})

const sample = [
  {
    id: 1, title: '高数教材', description: '笔记少', category: '教材书籍', price: 18,
    original_price: 35, campus: '东校区', condition: '九成新', owner: '甲', contact: '',
    image: '', favorite: false, views: 5, message_count: 0, status: '在售', created_at: '2026-12-24T00:00:00Z',
  },
]

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/user/:owner', component: UserView },
      { path: '/item/:id', component: { template: '<div/>' } },
    ],
  })
}

describe('用户主页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('按路由卖家拉取物品并渲染卡片', async () => {
    vi.mocked(api.listItems).mockResolvedValue([sample[0]])
    const router = makeRouter()
    router.push('/user/甲')
    await router.isReady()
    const wrapper = mount(UserView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    expect(api.listItems).toHaveBeenCalledWith({ owner: '甲' })
    expect(wrapper.text()).toContain('甲 的主页')
    expect(wrapper.text()).toContain('高数教材')
  })

  it('卖家没有在架物品时显示空状态', async () => {
    vi.mocked(api.listItems).mockResolvedValue([])
    const router = makeRouter()
    router.push('/user/乙')
    await router.isReady()
    const wrapper = mount(UserView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('暂时没有在架物品'))
  })
})
