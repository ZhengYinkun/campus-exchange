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
      deleteMessage: vi.fn(),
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
      { path: '/login', component: { template: '<div/>' } },
    ],
  })
}

describe('详情页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    localStorage.setItem('ce_token', 'tok-1')
    localStorage.setItem('ce_user', '丙')
    vi.clearAllMocks()
  })

  it('挂载后展示物品信息与留言', async () => {
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages).mockResolvedValue([
      { id: 1, item_id: 1, sender: '乙', content: '还在吗', created_at: '2026-12-28T09:00:00Z' },
    ])
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('高数教材'))
    expect(wrapper.text()).toContain('还在吗')
    expect(wrapper.find('.msg-time').text()).toBe('2026-12-28')
  })

  it('发送留言提交内容', async () => {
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
    expect(wrapper.text()).toContain('丙')
    await wrapper.find('textarea').setValue('想要')
    await wrapper.find('.btn.primary').trigger('click')
    expect(api.addMessage).toHaveBeenCalledWith(1, '想要', null)
  })

  it('未登录时留言区显示去登录入口', async () => {
    localStorage.clear()
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages).mockResolvedValue([])
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('去登录'))
    await wrapper.find('.login-tip .btn.primary').trigger('click')
    await vi.waitFor(() => expect(router.currentRoute.value.fullPath).toContain('/login'))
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

  it('本人留言显示删除入口并可删除', async () => {
    vi.mocked(api.getItem).mockResolvedValue(item)
    vi.mocked(api.listMessages)
      .mockResolvedValueOnce([
        { id: 1, item_id: 1, sender: '丙', content: '我的留言', created_at: '' },
        { id: 2, item_id: 1, sender: '乙', content: '他人留言', created_at: '' },
      ])
      .mockResolvedValueOnce([])
    vi.mocked(api.deleteMessage).mockResolvedValue(undefined)
    vi.stubGlobal('confirm', vi.fn(() => true))
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.text()).toContain('我的留言'))
    const delButtons = wrapper.findAll('.msg-del')
    expect(delButtons).toHaveLength(1)
    await delButtons[0].trigger('click')
    expect(api.deleteMessage).toHaveBeenCalledWith(1)
    await vi.waitFor(() => expect(api.listMessages).toHaveBeenCalledTimes(2))
  })

  it('点击物品图片弹出大图预览并可关闭', async () => {
    const withImg = { ...item, image: '/seed/book.jpg' }
    vi.mocked(api.getItem).mockResolvedValue(withImg)
    vi.mocked(api.listMessages).mockResolvedValue([])
    const router = makeRouter()
    router.push('/item/1')
    await router.isReady()
    const wrapper = mount(DetailView, { global: { plugins: [router] } })
    await vi.waitFor(() => expect(wrapper.find('.detail-img').exists()).toBe(true))
    expect(wrapper.find('.image-lightbox').exists()).toBe(false)
    await wrapper.find('.detail-img').trigger('click')
    expect(wrapper.find('.image-lightbox').exists()).toBe(true)
    expect(wrapper.find('.lightbox-img').attributes('src')).toBe('/seed/book.jpg')
    await wrapper.find('.lightbox-close').trigger('click')
    expect(wrapper.find('.image-lightbox').exists()).toBe(false)
  })
})
