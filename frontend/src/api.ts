/** 后端接口封装：统一处理基础路径与 JSON 解析。 */
import type { Item, ItemPayload, Message } from './types'

const BASE = import.meta.env.VITE_API_BASE ?? '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const resp = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!resp.ok) {
    const text = await resp.text()
    throw new Error(`请求失败 ${resp.status}: ${text}`)
  }
  if (resp.status === 204) return undefined as T
  return resp.json() as Promise<T>
}

export const api = {
  listItems: (keyword?: string, category?: string, campus?: string) => {
    const params = new URLSearchParams()
    if (keyword) params.set('keyword', keyword)
    if (category) params.set('category', category)
    if (campus) params.set('campus', campus)
    const qs = params.toString()
    return request<Item[]>(`/items${qs ? `?${qs}` : ''}`)
  },
  getItem: (id: number) => request<Item>(`/items/${id}`),
  createItem: (payload: ItemPayload) =>
    request<Item>('/items', { method: 'POST', body: JSON.stringify(payload) }),
  updateItem: (id: number, payload: ItemPayload) =>
    request<Item>(`/items/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  toggleFavorite: (id: number) =>
    request<Item>(`/items/${id}/favorite`, { method: 'PATCH' }),
  deleteItem: (id: number) =>
    request<void>(`/items/${id}`, { method: 'DELETE' }),
  listMessages: (itemId: number) =>
    request<Message[]>(`/messages/${itemId}`),
  addMessage: (itemId: number, sender: string, content: string) =>
    request<Message>(`/messages/${itemId}`, {
      method: 'POST',
      body: JSON.stringify({ sender, content }),
    }),
}
