import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createMemoryHistory } from 'vue-router'
import ProfileView from './ProfileView.vue'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, updateProfile: vi.fn() },
  }
})

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/profile', component: ProfileView },
      { path: '/login', component: { template: '<div/>' } },
    ],
  })
}

describe('资料修改页视图', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('未登录时跳转登录页', async () => {
    const router = makeRouter()
    const wrapper = mount(ProfileView, { global: { plugins: [router] } })
    await router.isReady()
    expect(router.currentRoute.value.path).toBe('/login')
  })

  it('修改昵称时调用资料接口', async () => {
    localStorage.setItem('ce_token', 'tok-test')
    localStorage.setItem('ce_user', '丙')
    vi.mocked(api.updateProfile).mockResolvedValue({ username: '丙', nickname: '小陈', token: 'tok-test' })
    const router = makeRouter()
    const wrapper = mount(ProfileView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('小陈')
    await wrapper.find('form').trigger('submit.prevent')
    await vi.waitFor(() => expect(api.updateProfile).toHaveBeenCalledWith(expect.objectContaining({ nickname: '小陈' })))
  })

  it('两次新密码不一致时拦截', async () => {
    localStorage.setItem('ce_token', 'tok-test')
    localStorage.setItem('ce_user', '丙')
    const router = makeRouter()
    const wrapper = mount(ProfileView, { global: { plugins: [router] } })
    await router.isReady()
    const inputs = wrapper.findAll('input')
    await inputs[2].setValue('old123')
    await inputs[3].setValue('new12345')
    await inputs[4].setValue('other999')
    await wrapper.find('form').trigger('submit.prevent')
    expect(wrapper.text()).toContain('不一致')
    expect(api.updateProfile).not.toHaveBeenCalled()
  })
})
