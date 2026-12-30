<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import { useAuthStore } from '../store/auth'
import { formatPrice } from '../types'
import { toast } from '../toast'

const store = useItemStore()
const auth = useAuthStore()
const router = useRouter()

onMounted(() => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/history')
    return
  }
  store.fetchHistory()
})

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}

function openDetail(id: number) {
  router.push(`/item/${id}`)
}

function goUser(owner: string) {
  router.push(`/user/${encodeURIComponent(owner)}`)
}

function goHome() {
  router.push('/')
}

async function onClear() {
  if (!confirm('确定清空浏览历史吗？')) return
  try {
    await store.clearHistory()
  } catch (e) {
    toast(e instanceof Error ? e.message : '清空失败，请稍后再试')
  }
}
</script>

<template>
  <section class="hero">
    <h1>最近浏览</h1>
    <p>最近看过的物品按浏览时间倒序排列，可随时清空。</p>
  </section>

  <div v-if="store.historyItems.length > 0" class="history-toolbar">
    <button class="btn" @click="onClear">清空历史</button>
  </div>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
  <button v-else-if="store.historyItems.length === 0" class="empty-card" @click="goHome">
    <span class="empty-title">还没有浏览记录</span>
    <span class="empty-desc">去首页逛逛，看过的物品会记录在这里</span>
    <span class="empty-btn">去逛逛</span>
  </button>

  <div v-else class="card-grid">
    <article v-for="item in store.historyItems" :key="item.id" class="item-card" @click="openDetail(item.id)">
      <div class="card-top">
        <span class="badge">{{ item.category }}</span>
        <div class="price-block">
          <span class="price">¥{{ formatPrice(item.price) }}</span>
          <span v-if="item.original_price > 0" class="original-price">原价 ¥{{ formatPrice(item.original_price) }}</span>
        </div>
      </div>
      <h3 class="card-title">{{ item.title }}</h3>
      <p class="card-desc">{{ item.description }}</p>
      <div class="card-footer">
        <span class="owner"><button class="owner-link" @click.stop="goUser(item.owner)">{{ item.owner }}</button></span>
        <span class="campus-tag">{{ item.campus }}</span>
        <span class="condition">{{ item.condition }}</span>
      </div>
      <div class="card-meta">
        <span>浏览 {{ item.views }} 次</span>
        <span>{{ formatDate(item.created_at) }}</span>
      </div>
    </article>
  </div>
</template>
