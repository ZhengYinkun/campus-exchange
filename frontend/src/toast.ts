/** 轻量全局提示：在页面顶部弹出，自动消失，不依赖组件状态。 */

let container: HTMLDivElement | null = null

function ensureContainer(): HTMLDivElement {
  if (!container) {
    container = document.createElement('div')
    container.className = 'toast-container'
    document.body.appendChild(container)
  }
  return container
}

export function toast(message: string, type: 'success' | 'error' = 'error'): void {
  if (!message) return
  const box = document.createElement('div')
  box.className = `toast toast-${type}`
  box.textContent = message
  ensureContainer().appendChild(box)
  window.setTimeout(() => box.remove(), 2600)
}
