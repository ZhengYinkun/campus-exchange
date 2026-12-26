import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import DetailView from './DetailView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: {
      ...actual.api,
      getItem: vi.fn(),
      listMessages: vi.fn(),
      toggleFavorite: vi.fn(),
      addMessage: vi.fn(),
    },
  }
})

const item = {
  id: 1, title: '高数教材', description: '笔记少', category: '教材书籍', price: 18,
  original_price: 35, campus: '东校区', condition: '九成新', owner: '甲', contact: '微信',
  image: '', favorite: false, views: 5, message_count: 1, status: '在售', created_at: '2026-12-24T00:00:00Z',
}

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/item/:id', component: DetailView },
    ],
  })
}

describe('详情页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('挂载后展示物品信息与留言', async () => {
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages).mockResolvedValue([
      { id: 1, item_id: 1, sender: '乙', content: '还在吗', created_at: '' },
    ])
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('高数教材'))
    expect(wrapper.text()).toContain('还在吗')
  })

  it('发送留言后刷新留言列表', async () => {
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages).mockResolvedValue([])
    vi.mocked(api.addMessage).mockResolvedValue({
      id: 2, item_id: 1, sender: '丙', content: '想要', created_at: '',
    })
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('高数教材'))
    await wrapper.findAll('input')[0].setValue('丙')
    await wrapper.find('textarea').setValue('想要')
    await wrapper.find('.btn.primary').trigger('click')
    expect(api.addMessage).toHaveBeenCalledWith(1, '丙', '想要')
  })

  it('点击收藏调用收藏接口', async () => {
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages).mockResolvedValue([])
    vi.mocked(api.toggleFavorite).mockResolvedValue({ ...item, favorite: true })
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('高数教材'))
    await wrapper.findAll('.btn')[0].trigger('click')
    expect(api.toggleFavorite).toHaveBeenCalledWith(1)
  })
})
