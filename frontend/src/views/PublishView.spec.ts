import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import PublishView from './PublishView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, createItem: vi.fn() },
  }
})

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/publish', component: PublishView },
      { path: '/item/:id', component: { template: '<div/>' } },
    ],
  })
}

describe('发布页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.setItem('ce_token', 'tok-test')
    localStorage.setItem('ce_user', '丙')
    vi.clearAllMocks()
  })

  it('标题为空时拦截提交并提示', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('请填写物品标题')
    expect(api.createItem).not.toHaveBeenCalled()
  })

  it('价格为负数时拦截提交并提示', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('台灯')
    await inputs[1].setValue('-5')
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('不小于 0')
    expect(api.createItem).not.toHaveBeenCalled()
  })

  it('填写完整后调用创建接口', async () => {
    vi.mocked(api.createItem).mockResolvedValue({
      id: 9, title: '台灯', description: '备用', category: '生活用品', price: 20,
      original_price: 40, campus: '东校区', condition: '八成新', owner: '丙', contact: '留言',
      image: '', favorite: false, views: 0, message_count: 0, status: '在售', created_at: '2026-12-24T00:00:00Z',
    })
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('台灯')
    await inputs[1].setValue('20')
    await inputs[2].setValue('40')
    await inputs[3].setValue('留言')
    await wrapper.find('textarea').setValue('备用台灯')
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(api.createItem).toHaveBeenCalled())
  })

  it('创建接口失败时显示错误信息', async () => {
    vi.mocked(api.createItem).mockRejectedValue(new Error('发布失败'))
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('台灯')
    await inputs[1].setValue('20')
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(wrapper.text()).toContain('发布失败'))
  })
})
