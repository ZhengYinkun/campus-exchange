import { describe, it, expect, vi } from 'vitest'
import { render, fireEvent } from '@testing-library/react'
import StatsBoard from './StatsBoard'

describe('React 统计看板组件', () => {
  it('渲染在架、收藏与各校区计数', () => {
    const { container } = render(
      <StatsBoard total={5} favoriteCount={2} campusCounts={{ 东校区: 2, 北校区: 3 }} />,
    )
    const text = container.textContent
    expect(text).toContain('5')
    expect(text).toContain('2')
    expect(text).toContain('在架物品')
    expect(text).toContain('收藏')
    expect(text).toContain('东校区')
    expect(text).toContain('北校区')
    expect(text).toContain('白云校区')
  })

  it('点击在架、收藏与校区卡片触发对应回调', () => {
    const onTotalClick = vi.fn()
    const onFavoriteClick = vi.fn()
    const onCampusClick = vi.fn()
    const { container } = render(
      <StatsBoard
        total={5}
        favoriteCount={2}
        campusCounts={{ 东校区: 2 }}
        onTotalClick={onTotalClick}
        onFavoriteClick={onFavoriteClick}
        onCampusClick={onCampusClick}
      />,
    )
    const cards = container.querySelectorAll('.stat-card-link')
    fireEvent.click(cards[0])
    expect(onTotalClick).toHaveBeenCalledTimes(1)
    fireEvent.click(cards[1])
    expect(onFavoriteClick).toHaveBeenCalledTimes(1)
    fireEvent.click(cards[2])
    expect(onCampusClick).toHaveBeenCalledWith('河源校区')
  })
})
