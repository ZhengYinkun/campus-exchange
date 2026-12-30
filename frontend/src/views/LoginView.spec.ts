import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import LoginView from './LoginView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, account: vi.fn() },
  }
})

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/login', component: LoginView },
      { path: '/', component: { template: '<div/>' } },
    ],
  })
}

describe('登录页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('用户名为空时拦截提交', async () => {
    const router = makeRouter()
    const wrapper = mount(LoginView, { global: { plugins: [router] } })
    await router.isReady()
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('请填写用户名')
    expect(api.account).not.toHaveBeenCalled()
  })

  it('填写账号后调用登录接口', async () => {
    vi.mocked(api.account).mockResolvedValue({ username: '丙', token: 'tok-9' })
    const router = makeRouter()
    const wrapper = mount(LoginView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('丙')
    await inputs[1].setValue('pw12345')
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(api.account).toHaveBeenCalledWith('丙', 'pw12345'))
  })
})
