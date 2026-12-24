import { describe, it, expect } from 'vitest'
import { render } from '@testing-library/react'
import StatsBoard from './StatsBoard'

describe('React 统计看板组件', () => {
  it('渲染三项统计数值', () => {
    const { container } = render(
      <StatsBoard total={5} favoriteCount={2} avgPrice={69} />,
    )
    const text = container.textContent
    expect(text).toContain('5')
    expect(text).toContain('2')
    expect(text).toContain('¥69')
    expect(text).toContain('在架物品')
    expect(text).toContain('收藏')
    expect(text).toContain('平均价格')
  })
})
