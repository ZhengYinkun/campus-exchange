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
    api: {
      ...actual.api,
      createItem: vi.fn(),
      updateItem: vi.fn(),
      listItems: vi.fn().mockResolvedValue([]),
    },
  }
})

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/publish', component: PublishView },
      { path: '/item/:id', component: { template: '<div/>' } },
      { path: '/drafts', component: { template: '<div/>' } },
      { path: '/login', component: { template: '<div/>' } },
    ],
  })
}

function fillRequired(wrapper: any) {
  const inputs = wrapper.findAll('input')
  return Promise.all([
    inputs[0].setValue('台灯'),
    inputs[1].setValue('20'),
    inputs[3].setValue('微信联系'),
    wrapper.find('textarea').setValue('备用台灯'),
  ])
}

function setCover(wrapper: any) {
  ;(wrapper.vm as any).form.image = 'data:image/jpeg;base64,abc'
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

  it('联系方式为空时拦截提交并提示', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('台灯')
    await inputs[1].setValue('20')
    await wrapper.find('textarea').setValue('备用台灯')
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('请填写联系方式')
    expect(api.createItem).not.toHaveBeenCalled()
  })

  it('描述为空时拦截提交并提示', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('台灯')
    await inputs[1].setValue('20')
    await inputs[3].setValue('微信联系')
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('请填写物品描述')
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
    await fillRequired(wrapper)
    setCover(wrapper)
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(api.createItem).toHaveBeenCalled())
  })

  it('未上传封面图时拦截发布并提示', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    await fillRequired(wrapper)
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('请上传封面图')
    expect(api.createItem).not.toHaveBeenCalled()
  })

  it('创建接口失败时显示错误信息', async () => {
    vi.mocked(api.createItem).mockRejectedValue(new Error('发布失败'))
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    await fillRequired(wrapper)
    setCover(wrapper)
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(wrapper.text()).toContain('发布失败'))
  })

  it('保存草稿不校验必填，按草稿状态保存', async () => {
    vi.mocked(api.createItem).mockResolvedValue({
      id: 10, title: '', description: '', category: '教材书籍', price: 0,
      original_price: 0, campus: '东校区', condition: '九成新', owner: '丙', contact: '',
      image: '', favorite: false, views: 0, message_count: 0, status: '草稿', created_at: '2026-12-24T00:00:00Z',
    })
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.find('.draft-btn').trigger('click')
    await vi.waitFor(() => expect(api.createItem).toHaveBeenCalled())
    const payload = vi.mocked(api.createItem).mock.calls[0][0]
    expect(payload.status).toBe('草稿')
  })

  it('选择非图片文件时提示格式不符', async () => {
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    const file = new File(['hello'], 'note.txt', { type: 'text/plain' })
    const input = wrapper.find('input[type="file"]')
    Object.defineProperty(input.element, 'files', { value: [file], configurable: true })
    await input.trigger('change')
    expect(wrapper.text()).toContain('图片格式')
  })

  it('新建时带出本人上次发布的校区并提示', async () => {
    vi.mocked(api.listItems).mockResolvedValue([
      {
        id: 3, title: '旧物', description: '备用', category: '生活用品', price: 12,
        original_price: 20, campus: '西校区', condition: '九成新', owner: '丙', contact: '留言',
        image: '', favorite: false, views: 5, message_count: 0, status: '在售', created_at: '2026-12-24T00:00:00Z',
      },
    ])
    const router = makeRouter()
    const wrapper = mount(PublishView, { global: { plugins: [router] } })
    await router.isReady()
    await vi.waitFor(() => expect(wrapper.text()).toContain('已沿用你上次发布的 西校区'))
    const selects = wrapper.findAll('select')
    const campusSelect = selects[1].element as HTMLSelectElement
    expect(campusSelect.value).toBe('西校区')
  })
})
