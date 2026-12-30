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
    api: {
      ...actual,
      publicProfile: vi.fn(),
      publicItems: vi.fn(),
      publicFavorites: vi.fn(),
      publicMessages: vi.fn(),
    },
  }
})

const profile = {
  username: 'jia',
  nickname: '甲',
  show_favorites: true,
  show_messages: true,
  on_sale: 1,
  favorites_count: 0,
  messages_count: 0,
}

const sample = [
  {
    id: 1, title: '高数教材', description: '笔记少', category: '教材书籍', price: 18,
    original_price: 35, campus: '东校区', condition: '九成新', owner: '甲', contact: '',
    image: '', images: [], favorite: false, views: 5, message_count: 0, status: '在售', created_at: '2026-12-24T00:00:00Z',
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

  it('按路由卖家拉取公开主页并渲染发布物品', async () => {
    vi.mocked(api.publicProfile).mockResolvedValue(profile)
    vi.mocked(api.publicItems).mockResolvedValue([sample[0]])
    vi.mocked(api.publicFavorites).mockResolvedValue([])
    vi.mocked(api.publicMessages).mockResolvedValue([])
    const router = makeRouter()
    router.push('/user/甲')
    await router.isReady()
    const wrapper = mount(UserView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.findAll('.item-card')).toHaveLength(1))
    expect(api.publicItems).toHaveBeenCalledWith('甲')
    expect(wrapper.text()).toContain('甲 的主页')
    expect(wrapper.text()).toContain('高数教材')
  })

  it('卖家没有在架物品时显示空状态', async () => {
    vi.mocked(api.publicProfile).mockResolvedValue(profile)
    vi.mocked(api.publicItems).mockResolvedValue([])
    vi.mocked(api.publicFavorites).mockResolvedValue([])
    vi.mocked(api.publicMessages).mockResolvedValue([])
    const router = makeRouter()
    router.push('/user/乙')
    await router.isReady()
    const wrapper = mount(UserView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('暂时没有符合条件的物品'))
  })
})
