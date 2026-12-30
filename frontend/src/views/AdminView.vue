<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import { useAuthStore } from '../store/auth'
import { api, getToken } from '../api'
import { formatPrice, type Item, type AdminUser } from '../types'
import { toast } from '../toast'

const store = useItemStore()
const auth = useAuthStore()
const router = useRouter()

const userItems = ref<Item[]>([])
const userItemsOpen = ref(false)

onMounted(() => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/admin')
    return
  }
  if (!auth.isAdmin) {
    router.push('/')
    return
  }
  store.fetchStatistics()
  store.fetchAdminItems()
  store.fetchAdminUsers()
  store.fetchReports()
  store.fetchAuditLogs()
})

async function adminSetStatus(item: { id: number }, status: string) {
  try {
    await api.adminSetStatus(item.id, status)
    await store.fetchAdminItems()
    toast('状态已更新', 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败，请稍后再试')
  }
}

async function adminRemove(item: { id: number; title: string }) {
  if (!confirm(`确定删除物品「${item.title}」吗？`)) return
  try {
    await api.adminDeleteItem(item.id)
    store.removeLocalItem(item.id)
    await store.fetchAdminUsers()
    toast('物品已删除', 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '删除失败，请稍后再试')
  }
}

async function resolveReport(id: number, action: string) {
  try {
    await api.resolveReport(id, action)
    await store.fetchReports()
    await store.fetchAdminItems()
    toast(action === 'resolved' ? '已下架相关物品' : '已驳回举报', 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败')
  }
}

async function toggleUserStatus(u: AdminUser) {
  const next = u.status === 'disabled' ? 'active' : 'disabled'
  if (next === 'disabled' && !confirm(`确定停用用户「${u.nickname || u.username}」吗？`)) return
  try {
    await api.adminSetUserStatus(u.id, next)
    await store.fetchAdminUsers()
    toast(next === 'disabled' ? '账号已停用' : '账号已启用', 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败')
  }
}

async function resetPassword(u: AdminUser) {
  if (!confirm(`确定重置用户「${u.nickname || u.username}」的密码吗？`)) return
  try {
    const res = await api.adminResetPassword(u.id)
    toast(`临时密码：${res.temp_password}（请转告用户）`, 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败')
  }
}

async function viewUserItems(u: AdminUser) {
  try {
    userItems.value = await api.adminUserItems(u.id)
    userItemsOpen.value = true
  } catch (e) {
    toast(e instanceof Error ? e.message : '加载失败')
  }
}

async function downloadCsv(kind: string) {
  try {
    const resp = await fetch(api.exportCsv(kind), {
      headers: { Authorization: `Bearer ${getToken()}` },
    })
    if (!resp.ok) throw new Error('导出失败')
    const blob = await resp.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${kind}.csv`
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    toast(e instanceof Error ? e.message : '导出失败')
  }
}

const overview = computed(() => store.statistics?.overview ?? null)
const maxDaily = computed(() =>
  Math.max(1, ...(store.statistics?.daily_published.map((d) => d.count) ?? [1])),
)
const maxTop = computed(() =>
  Math.max(1, ...(store.statistics?.top_items.map((t) => t.views) ?? [1])),
)

function formatDay(day: string) {
  return day.slice(5)
}
</script>

<template>
  <section class="hero">
    <h1>后台管理</h1>
    <p>站点物品、收藏、留言与用户的整体情况一览。</p>
  </section>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>

  <template v-else-if="store.statistics && overview">
    <div class="stat-cards">
      <div class="stat-card">
        <span class="stat-num">{{ overview.on_sale }}</span>
        <span class="stat-label">在架物品</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ overview.items_total }}</span>
        <span class="stat-label">物品总数</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ overview.favorites_total }}</span>
        <span class="stat-label">收藏总数</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ overview.messages_total }}</span>
        <span class="stat-label">留言总数</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ overview.users_total }}</span>
        <span class="stat-label">用户总数</span>
      </div>
    </div>

    <div class="admin-grid">
      <section class="admin-panel">
        <h2>近 7 天发布趋势</h2>
        <div class="bar-chart">
          <div v-for="d in store.statistics.daily_published" :key="d.day" class="bar-col">
            <div class="bar-track">
              <div class="bar-fill" :style="{ height: `${(d.count / maxDaily) * 100}%` }"></div>
            </div>
            <span class="bar-value">{{ d.count }}</span>
            <span class="bar-label">{{ formatDay(d.day) }}</span>
          </div>
        </div>
      </section>

      <section class="admin-panel">
        <h2>分类在架分布</h2>
        <ul class="dist-list">
          <li v-for="c in store.statistics.category_distribution" :key="c.category">
            <span>{{ c.category }}</span>
            <span class="dist-count">{{ c.count }}</span>
          </li>
        </ul>
      </section>

      <section class="admin-panel">
        <h2>校区在架分布</h2>
        <ul class="dist-list">
          <li v-for="c in store.statistics.campus_distribution" :key="c.campus">
            <span>{{ c.campus }}</span>
            <span class="dist-count">{{ c.count }}</span>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>热门物品 Top{{ store.statistics.top_items.length }}</h2>
        <ul class="top-list">
          <li v-for="t in store.statistics.top_items" :key="t.id" class="top-item">
            <div class="top-main">
              <strong>{{ t.title }}</strong>
              <span class="top-meta">{{ t.category }} · {{ t.campus }} · {{ t.owner }}</span>
            </div>
            <div class="top-side">
              <span class="price">¥{{ formatPrice(t.price) }}</span>
              <span class="top-views">浏览 {{ t.views }}</span>
            </div>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>物品管理（{{ store.adminItems.length }}）</h2>
        <ul class="top-list">
          <li v-for="item in store.adminItems" :key="item.id" class="top-item">
            <div class="top-main">
              <strong>{{ item.title }}</strong>
              <span class="top-meta">{{ item.category }} · {{ item.campus }} · {{ item.owner }} · {{ item.status }}</span>
            </div>
            <div class="top-side">
              <span class="price">¥{{ formatPrice(item.price) }}</span>
              <div class="admin-actions">
                <template v-if="item.status === '在售'">
                  <button class="btn" @click="adminSetStatus(item, '已售出')">标记售出</button>
                  <button class="btn" @click="adminSetStatus(item, '已下架')">下架</button>
                </template>
                <button v-else class="btn" @click="adminSetStatus(item, '在售')">重新上架</button>
                <button class="btn" @click="adminRemove(item)">删除</button>
              </div>
            </div>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>用户列表（{{ store.adminUsers.length }}）</h2>
        <ul class="top-list">
          <li v-for="u in store.adminUsers" :key="u.id" class="top-item">
            <div class="top-main">
              <strong>{{ u.nickname || u.username }}（{{ u.username }}）</strong>
              <span class="top-meta">
                {{ u.role === 'admin' ? '管理员' : '普通用户' }} · {{ u.items_count }} 件物品 · 浏览 {{ u.views }} ·
                <span :class="{ 'off-tag': u.status === 'disabled' }">{{ u.status === 'disabled' ? '已停用' : '正常' }}</span>
              </span>
            </div>
            <div class="admin-actions">
              <button class="btn" @click="viewUserItems(u)">查看物品</button>
              <button v-if="u.role !== 'admin'" class="btn" @click="toggleUserStatus(u)">
                {{ u.status === 'disabled' ? '启用' : '停用' }}
              </button>
              <button v-if="u.role !== 'admin'" class="btn" @click="resetPassword(u)">重置密码</button>
            </div>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>举报管理（{{ store.reports.length }}）</h2>
        <ul class="top-list">
          <li v-for="r in store.reports" :key="r.id" class="top-item">
            <div class="top-main">
              <strong>{{ r.item_title }}</strong>
              <span class="top-meta">{{ r.reason }} · 举报人：{{ r.reporter }} · {{ r.detail }}</span>
            </div>
            <div class="admin-actions">
              <span v-if="r.status === 'pending'" class="off-tag">待处理</span>
              <span v-else-if="r.status === 'resolved'" class="off-tag">已处理</span>
              <span v-else class="off-tag">已驳回</span>
              <template v-if="r.status === 'pending'">
                <button class="btn" @click="resolveReport(r.id, 'resolved')">下架物品</button>
                <button class="btn" @click="resolveReport(r.id, 'dismissed')">驳回</button>
              </template>
            </div>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>后台操作记录（{{ store.auditLogs.length }}）</h2>
        <ul class="dist-list">
          <li v-for="log in store.auditLogs" :key="log.id">
            <span>{{ log.actor }} · {{ log.action }} · {{ log.detail }}</span>
            <span class="top-meta">{{ log.created_at.slice(0, 10) }}</span>
          </li>
        </ul>
      </section>

      <section class="admin-panel admin-panel-wide">
        <h2>报表导出</h2>
        <div class="admin-actions">
          <button class="btn" @click="downloadCsv('items')">导出物品报表</button>
          <button class="btn" @click="downloadCsv('messages')">导出留言报表</button>
          <button class="btn" @click="downloadCsv('users')">导出用户报表</button>
        </div>
      </section>
    </div>

    <div v-if="userItemsOpen" class="modal-mask" @click.self="userItemsOpen = false">
      <div class="modal">
        <h2>用户物品（{{ userItems.length }}）</h2>
        <ul class="top-list">
          <li v-for="it in userItems" :key="it.id" class="top-item">
            <div class="top-main">
              <strong>{{ it.title }}</strong>
              <span class="top-meta">{{ it.category }} · {{ it.status }}</span>
            </div>
            <span class="price">¥{{ formatPrice(it.price) }}</span>
          </li>
        </ul>
        <div class="form-actions">
          <button class="btn" @click="userItemsOpen = false">关闭</button>
        </div>
      </div>
    </div>
  </template>
</template>
