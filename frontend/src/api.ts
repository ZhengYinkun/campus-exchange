/** 后端接口封装：统一处理基础路径、鉴权头与 JSON 解析。 */
import type { Item, ItemPayload, Message } from './types'

const BASE = import.meta.env.VITE_API_BASE ?? '/api'
const TOKEN_KEY = 'ce_token'
const USER_KEY = 'ce_user'

export function getToken(): string {
  return localStorage.getItem(TOKEN_KEY) ?? ''
}

export function saveSession(token: string, username: string) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, username)
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}

export function getUsername(): string {
  return localStorage.getItem(USER_KEY) ?? ''
}

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const token = getToken()
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers['Authorization'] = `Bearer ${token}`
  const resp = await fetch(`${BASE}${url}`, {
    headers,
    ...options,
  })
  if (!resp.ok) {
    const text = await resp.text()
    throw new Error(`请求失败 ${resp.status}: ${text}`)
  }
  if (resp.status === 204) return undefined as T
  return resp.json() as Promise<T>
}

export interface ItemQuery {
  keyword?: string
  category?: string
  campus?: string
  owner?: string
  favorite?: boolean
  status?: string
  sort?: string
  minPrice?: number | ''
  maxPrice?: number | ''
}

export const api = {
  listItems: (query: ItemQuery = {}) => {
    const params = new URLSearchParams()
    if (query.keyword) params.set('keyword', query.keyword)
    if (query.category) params.set('category', query.category)
    if (query.campus) params.set('campus', query.campus)
    if (query.owner) params.set('owner', query.owner)
    if (query.favorite) params.set('favorite', 'true')
    if (query.status) params.set('status', query.status)
    if (query.sort) params.set('sort', query.sort)
    if (query.minPrice !== '' && query.minPrice !== undefined) params.set('min_price', String(query.minPrice))
    if (query.maxPrice !== '' && query.maxPrice !== undefined) params.set('max_price', String(query.maxPrice))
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
  deleteMessage: (messageId: number) =>
    request<void>(`/messages/${messageId}`, { method: 'DELETE' }),
  account: (username: string, password: string) =>
    request<{ username: string; nickname: string; token: string }>('/auth/account', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<{ username: string; nickname: string; token: string }>('/auth/me'),
  updateProfile: (payload: { nickname?: string; old_password?: string; new_password?: string }) =>
    request<{ username: string; nickname: string; token: string }>('/auth/profile', {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),
  logout: () => request<void>('/auth/logout', { method: 'POST' }),
}
