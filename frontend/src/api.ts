/** 后端接口封装：统一处理基础路径、鉴权头与 JSON 解析。 */
import type { AdminUser, AuditLog, HomeStats, Item, ItemPayload, Message, PublicProfile, Report, Statistics } from './types'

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
    let detail = text
    try {
      const parsed = JSON.parse(text)
      if (parsed && typeof parsed.detail === 'string') detail = parsed.detail
    } catch {
      // 非 JSON 错误响应保留原文
    }
    if (resp.status === 401) {
      clearSession()
      window.dispatchEvent(new Event('ce:unauthorized'))
      const current = (window.location.hash || '#/').replace(/^#/, '') || '/'
      if (!current.startsWith('/login')) {
        window.location.hash = `/login?redirect=${encodeURIComponent(current)}`
      }
    }
    const error = new Error(`请求失败 ${resp.status}: ${detail}`) as Error & { status?: number }
    error.status = resp.status
    throw error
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

export interface SessionUser {
  username: string
  nickname: string
  token: string
  role?: string
  show_favorites?: boolean
  show_messages?: boolean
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
  setItemStatus: (id: number, status: string) =>
    request<Item>(`/items/${id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) }),
  toggleFavorite: (id: number) =>
    request<Item>(`/items/${id}/favorite`, { method: 'PATCH' }),
  deleteItem: (id: number) =>
    request<void>(`/items/${id}`, { method: 'DELETE' }),
  adminUsers: () => request<AdminUser[]>('/admin/users'),
  adminItems: () => request<Item[]>('/admin/items'),
  adminSetStatus: (id: number, status: string) =>
    request<Item>(`/admin/items/${id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) }),
  adminDeleteItem: (id: number) =>
    request<void>(`/admin/items/${id}`, { method: 'DELETE' }),
  adminSetUserStatus: (id: number, status: string) =>
    request<{ ok: boolean; status: string }>(`/admin/users/${id}/status?status=${status}`, { method: 'PATCH' }),
  adminResetPassword: (id: number) =>
    request<{ ok: boolean; temp_password: string }>(`/admin/users/${id}/reset-password`, { method: 'POST' }),
  adminUserItems: (id: number) => request<Item[]>(`/admin/users/${id}/items`),
  adminReports: () => request<Report[]>('/admin/reports'),
  resolveReport: (id: number, action: string) =>
    request<{ ok: boolean; status: string }>(`/admin/reports/${id}?action=${action}`, { method: 'PATCH' }),
  auditLogs: () => request<AuditLog[]>('/admin/audit-logs'),
  exportCsv: (kind: string) => `${BASE}/admin/export/${kind}`,
  listMessages: (itemId: number) =>
    request<Message[]>(`/messages/${itemId}`),
  addMessage: (itemId: number, content: string, replyTo?: number | null) =>
    request<Message>(`/messages/${itemId}`, {
      method: 'POST',
      body: JSON.stringify({ content, reply_to: replyTo ?? null }),
    }),
  deleteMessage: (messageId: number) =>
    request<void>(`/messages/${messageId}`, { method: 'DELETE' }),
  myInbox: () => request<Message[]>('/messages/inbox/me'),
  submitReport: (itemId: number, reason: string, detail: string) =>
    request<{ ok: boolean; message: string }>(`/reports/${itemId}`, {
      method: 'POST',
      body: JSON.stringify({ reason, detail }),
    }),
  hotKeywords: () => request<string[]>('/items/hot-keywords'),
  homeStats: () => request<HomeStats>('/items/stats'),
  listHistory: () => request<Item[]>('/history'),
  clearHistory: () => request<void>('/history', { method: 'DELETE' }),
  statistics: () => request<Statistics>('/admin/statistics'),
  account: (username: string, password: string) =>
    request<SessionUser>('/auth/account', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<SessionUser>('/auth/me'),
  updateProfile: (payload: {
    nickname?: string
    old_password?: string
    new_password?: string
    show_favorites?: boolean
    show_messages?: boolean
  }) =>
    request<SessionUser>('/auth/profile', {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),
  logout: () => request<void>('/auth/logout', { method: 'POST' }),
  publicProfile: (username: string) =>
    request<PublicProfile>(`/users/${encodeURIComponent(username)}`),
  publicItems: (username: string) =>
    request<Item[]>(`/users/${encodeURIComponent(username)}/items`),
  publicFavorites: (username: string) =>
    request<Item[]>(`/users/${encodeURIComponent(username)}/favorites`),
  publicMessages: (username: string) =>
    request<Message[]>(`/users/${encodeURIComponent(username)}/messages`),
}
