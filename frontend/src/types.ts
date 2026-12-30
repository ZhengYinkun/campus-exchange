/** 前后端共享的类型定义。 */

/** 可选校区列表。 */
export const CAMPUSES = ['河源校区', '东校区', '西校区', '北校区', '白云校区'] as const

/** 排序方式。 */
export const SORT_OPTIONS = [
  { value: 'latest', label: '最新发布' },
  { value: 'earliest', label: '最早发布' },
  { value: 'views', label: '最多浏览' },
  { value: 'messages', label: '最多留言' },
  { value: 'likes', label: '最多收藏' },
  { value: 'price_desc', label: '价格从高到低' },
  { value: 'price_asc', label: '价格从低到高' },
  { value: 'price_custom', label: '价格自定义' },
] as const

/** 可选分类列表。 */
export const CATEGORIES = ['教材书籍', '生活用品', '数码电子', '运动户外', '交通工具'] as const

export interface Item {
  id: number
  title: string
  description: string
  category: string
  price: number
  original_price: number
  campus: string
  condition: string
  owner: string
  contact: string
  image: string
  images: string[]
  favorite: boolean
  views: number
  message_count: number
  status: string
  created_at: string
}

/** 价格展示：整数不带小数，非整数最多保留一位。 */
export function formatPrice(n: number): string {
  return Number.isInteger(n) ? String(n) : n.toFixed(1)
}

export interface Message {
  id: number
  item_id: number
  item_title?: string
  sender: string
  content: string
  reply_to?: number | null
  reply_sender?: string | null
  reply_content?: string | null
  mine?: boolean
  created_at: string
}

/** 举报工单。 */
export interface Report {
  id: number
  item_id: number
  item_title: string
  reporter: string
  reason: string
  detail: string
  status: string
  created_at: string
}

/** 后台审计记录。 */
export interface AuditLog {
  id: number
  actor: string
  action: string
  target_type: string
  target_id: number
  detail: string
  created_at: string
}

/** 首页看板全量统计。 */
export interface HomeStats {
  total: number
  campus_counts: Record<string, number>
}

/** 他人公开主页信息（含隐私开关与模块计数）。 */
export interface PublicProfile {
  username: string
  nickname: string
  show_favorites: boolean
  show_messages: boolean
  on_sale: number
  favorites_count: number
  messages_count: number
}

/** 后台站点统计概览。 */export interface Statistics {
  overview: {
    items_total: number
    on_sale: number
    favorites_total: number
    messages_total: number
    users_total: number
  }
  category_distribution: { category: string; count: number }[]
  campus_distribution: { campus: string; count: number }[]
  daily_published: { day: string; count: number }[]
  top_items: {
    id: number
    title: string
    category: string
    price: number
    campus: string
    owner: string
    views: number
  }[]
}

/** 后台用户一览。 */
export interface AdminUser {
  id: number
  username: string
  nickname: string
  role: string
  status: string
  items_count: number
  views: number
}

/** 他人主页公开资料与隐私开关。 */
export interface PublicProfile {
  username: string
  nickname: string
  show_favorites: boolean
  show_messages: boolean
  on_sale: number
  favorites_count: number
  messages_count: number
}

export interface ItemPayload {
  title: string
  description: string
  category: string
  price: number
  original_price: number
  campus: string
  condition: string
  owner?: string
  contact: string
  image: string
  images: string[]
  status: string
}
