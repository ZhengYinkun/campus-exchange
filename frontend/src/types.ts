/** 前后端共享的类型定义。 */

/** 可选校区列表。 */
export const CAMPUSES = ['河源校区', '东校区', '西校区', '北校区', '白云校区'] as const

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
  status: string
  created_at: string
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
  owner: string
  contact: string
  image: string
  favorite: boolean
  status: string
}
