import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from './api'

describe('api 封装', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
    localStorage.clear()
  })

  it('listItems 拼接关键词、分类、校区与排序参数', async () => {
    vi.mocked(fetch).mockResolvedValue({
      ok: true,
      status: 200,
      json: () => Promise.resolve([]),
    } as Response)
    await api.listItems({ keyword: '书', category: '教材书籍', campus: '东校区', sort: 'latest' })
    const url = decodeURIComponent(vi.mocked(fetch).mock.calls[0][0] as string)
    expect(url).toContain('/items?')
    expect(url).toContain('keyword=书')
    expect(url).toContain('category=教材书籍')
    expect(url).toContain('campus=东校区')
    expect(url).toContain('sort=latest')
  })

  it('listItems 无参数时不带查询串', async () => {
    vi.mocked(fetch).mockResolvedValue({
      ok: true,
      status: 200,
      json: () => Promise.resolve([]),
    } as Response)
    await api.listItems()
    const url = vi.mocked(fetch).mock.calls[0][0] as string
    expect(url).toBe('/api/items')
  })

  it('请求携带 Bearer 鉴权头', async () => {
    localStorage.setItem('ce_token', 'tok-123')
    vi.mocked(fetch).mockResolvedValue({
      ok: true,
      status: 200,
      json: () => Promise.resolve([]),
    } as Response)
    await api.listItems()
    const [, init] = vi.mocked(fetch).mock.calls[0]
    expect((init as RequestInit).headers).toMatchObject({ Authorization: 'Bearer tok-123' })
  })

  it('addMessage 以 POST 发送 JSON', async () => {
    vi.mocked(fetch).mockResolvedValue({
      ok: true,
      status: 201,
      json: () => Promise.resolve({ id: 1, item_id: 3, sender: '甲', content: '在吗', created_at: '' }),
    } as Response)
    const msg = await api.addMessage(3, '在吗')
    const [, init] = vi.mocked(fetch).mock.calls[0]
    expect((init as RequestInit).method).toBe('POST')
    expect(JSON.parse((init as RequestInit).body as string)).toEqual({ content: '在吗', reply_to: null })
    expect(msg.content).toBe('在吗')
  })

  it('非 2xx 抛出错误', async () => {
    vi.mocked(fetch).mockResolvedValue({
      ok: false,
      status: 404,
      text: () => Promise.resolve('not found'),
    } as Response)
    await expect(api.getItem(999)).rejects.toThrow(/404/)
  })

  it('401 时清除本地会话、派发事件并跳转登录', async () => {
    localStorage.setItem('ce_token', 'tok-123')
    localStorage.setItem('ce_user', '丙')
    window.location.hash = '#/item/1'
    let eventFired = false
    window.addEventListener('ce:unauthorized', () => { eventFired = true })
    vi.mocked(fetch).mockResolvedValue({
      ok: false,
      status: 401,
      text: () => Promise.resolve('unauthorized'),
    } as Response)
    await expect(api.getItem(1)).rejects.toThrow(/401/)
    expect(localStorage.getItem('ce_token')).toBeNull()
    expect(localStorage.getItem('ce_user')).toBeNull()
    expect(eventFired).toBe(true)
    expect(window.location.hash).toContain('/login?redirect=')
  })
})
