/** 前后端共享的类型定义。 */
export interface Item {
  id: number
  title: string
  description: string
  category: string
  price: number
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
  condition: string
  owner: string
  contact: string
  image: string
  favorite: boolean
  status: string
}
