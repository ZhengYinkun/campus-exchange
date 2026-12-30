import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from './auth'
import { api } from '../api'

vi.mock('../api', async () => {
  const actual = await vi.importActual<typeof import('../api')>('../api')
  return {
    ...actual,
    api: { ...actual.api, account: vi.fn(), me: vi.fn(), logout: vi.fn() },
  }
})

describe('auth store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('login 保存会话与用户名', async () => {
    vi.mocked(api.account).mockResolvedValue({ username: '丙', token: 'tok-9' })
    const store = useAuthStore()
    await store.login('丙', 'pw')
    expect(store.isLogin).toBe(true)
    expect(store.username).toBe('丙')
    expect(store.isAdmin).toBe(false)
    expect(localStorage.getItem('ce_token')).toBe('tok-9')
  })

  it('admin 角色登录后标记为管理员', async () => {
    vi.mocked(api.account).mockResolvedValue({ username: 'admin', token: 'tok-a', role: 'admin' })
    const store = useAuthStore()
    await store.login('admin', 'pw')
    expect(store.isAdmin).toBe(true)
  })

  it('restore 有效 token 恢复用户名', async () => {
    localStorage.setItem('ce_token', 'tok-9')
    localStorage.setItem('ce_user', '丙')
    vi.mocked(api.me).mockResolvedValue({ username: '丙' })
    const store = useAuthStore()
    await store.restore()
    expect(store.username).toBe('丙')
  })

  it('restore token 失效时清空本地状态', async () => {
    localStorage.setItem('ce_token', 'bad')
    vi.mocked(api.me).mockRejectedValue(new Error('401'))
    const store = useAuthStore()
    await store.restore()
    expect(store.isLogin).toBe(false)
    expect(localStorage.getItem('ce_token')).toBeNull()
  })

  it('logout 退出并清空会话', async () => {
    vi.mocked(api.account).mockResolvedValue({ username: '丙', token: 'tok-9' })
    vi.mocked(api.logout).mockResolvedValue(undefined)
    const store = useAuthStore()
    await store.login('丙', 'pw')
    await store.logout()
    expect(store.isLogin).toBe(false)
    expect(localStorage.getItem('ce_token')).toBeNull()
  })
})
