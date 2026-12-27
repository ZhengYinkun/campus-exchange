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
  sender: string
  content: string
  created_at: string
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
  status: string
}
