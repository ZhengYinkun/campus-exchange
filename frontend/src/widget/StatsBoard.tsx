/**
 * 跨框架嵌入的 React 组件：商品统计看板。
 * 由 Vue3 主应用通过 veaury 挂载，接收 Vue 侧传入的统计数据。
 */
import { CAMPUSES } from '../types'

interface StatsBoardProps {
  total: number
  favoriteCount: number
  campusCounts: Record<string, number>
}

export default function StatsBoard({ total, favoriteCount, campusCounts }: StatsBoardProps) {
  return (
    <section className="stats-board">
      <div className="stat-card">
        <span className="stat-value">{total}</span>
        <span className="stat-label">在架物品</span>
      </div>
      <div className="stat-card">
        <span className="stat-value">{favoriteCount}</span>
        <span className="stat-label">收藏</span>
      </div>
      {CAMPUSES.map((c) => (
        <div className="stat-card" key={c}>
          <span className="stat-value">{campusCounts[c] ?? 0}</span>
          <span className="stat-label">{c}</span>
        </div>
      ))}
    </section>
  )
}
