<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import { CATEGORIES, formatPrice, type Item, type Message, type PublicProfile } from '../types'

const route = useRoute()
const router = useRouter()

const owner = decodeURIComponent(String(route.params.owner ?? ''))
const profile = ref<PublicProfile | null>(null)
const items = ref<Item[]>([])
const favorites = ref<Item[]>([])
const messages = ref<Message[]>([])
const loading = ref(false)
const error = ref('')
const activeTab = ref<'items' | 'favorites' | 'messages'>('items')
const category = ref('')
const favForbidden = ref(false)
const msgForbidden = ref(false)

const filteredItems = computed(() =>
  category.value ? items.value.filter((i) => i.category === category.value) : items.value,
)

const stats = computed(() => ({
  onSale: profile.value?.on_sale ?? 0,
  favorites: profile.value?.favorites_count ?? 0,
  messages: profile.value?.messages_count ?? 0,
}))

function openDetail(id: number) {
  router.push(`/item/${id}`)
}

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}

async function loadProfile() {
  loading.value = true
  error.value = ''
  try {
    profile.value = await api.publicProfile(owner)
    await Promise.all([loadItems(), loadFavorites(), loadMessages()])
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  } finally {
    loading.value = false
  }
}

async function loadItems() {
  items.value = await api.publicItems(owner)
}

async function loadFavorites() {
  if (!profile.value?.show_favorites) return
  try {
    favorites.value = await api.publicFavorites(owner)
    favForbidden.value = false
  } catch {
    favorites.value = []
    favForbidden.value = true
  }
}

async function loadMessages() {
  if (!profile.value?.show_messages) return
  try {
    messages.value = await api.publicMessages(owner)
    msgForbidden.value = false
  } catch {
    messages.value = []
    msgForbidden.value = true
  }
}

onMounted(loadProfile)
</script>

<template>
  <section class="hero">
    <h1>{{ profile?.nickname || owner }} 的主页</h1>
    <p>查看 TA 发布的物品、收藏与留言。</p>
  </section>

  <div v-if="profile" class="stat-cards">
    <div class="stat-card"><span class="stat-num">{{ stats.onSale }}</span><span class="stat-label">在售物品</span></div>
    <div class="stat-card"><span class="stat-num">{{ stats.favorites }}</span><span class="stat-label">收藏</span></div>
    <div class="stat-card"><span class="stat-num">{{ stats.messages }}</span><span class="stat-label">留言</span></div>
  </div>

  <p v-if="loading" class="hint">加载中…</p>
  <p v-else-if="error" class="hint error">{{ error }}</p>

  <template v-else-if="profile">
    <div class="user-tabs">
      <button
        class="user-tab"
        :class="{ 'user-tab-on': activeTab === 'items' }"
        @click="activeTab = 'items'"
      >发布（{{ items.length }}）</button>
      <button
        class="user-tab"
        :class="{ 'user-tab-on': activeTab === 'favorites' }"
        @click="activeTab = 'favorites'"
      >收藏（{{ favorites.length }}）</button>
      <button
        class="user-tab"
        :class="{ 'user-tab-on': activeTab === 'messages' }"
        @click="activeTab = 'messages'"
      >留言（{{ messages.length }}）</button>
    </div>

    <section v-if="activeTab === 'items'">
      <section v-if="items.length" class="toolbar">
        <select v-model="category" class="category-select">
          <option value="">全部分类</option>
          <option v-for="c in CATEGORIES" :key="c" :value="c">{{ c }}</option>
        </select>
      </section>
      <button v-if="filteredItems.length === 0" class="empty-card" @click="router.push('/')">
        <span class="empty-title">暂时没有符合条件的物品</span>
        <span class="empty-desc">这位卖家目前还没有上架可交易的物品</span>
        <span class="empty-btn">回首页逛逛</span>
      </button>
      <div v-else class="card-grid">
        <article v-for="item in filteredItems" :key="item.id" class="item-card" @click="openDetail(item.id)">
          <div v-if="item.image" class="card-thumb-wrap">
            <img :src="item.image" class="card-thumb" alt="物品图片" />
            <span v-if="(item.images ?? []).length" class="thumb-count">+{{ item.images.length }}</span>
          </div>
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
            <span class="owner">{{ item.owner }}</span>
            <span class="campus-tag">{{ item.campus }}</span>
            <span class="condition">{{ item.condition }}</span>
          </div>
          <div class="card-meta">
            <span>浏览 {{ item.views }} 次</span>
            <span>{{ formatDate(item.created_at) }}</span>
          </div>
        </article>
      </div>
    </section>

    <section v-if="activeTab === 'favorites'">
      <div v-if="!profile.show_favorites" class="inbox-empty">
        <p>这位卖家已隐藏收藏。</p>
      </div>
      <div v-else-if="favForbidden" class="inbox-empty">
        <p>收藏暂时无法展示。</p>
      </div>
      <div v-else-if="favorites.length === 0" class="empty-card">
        <span class="empty-title">还没有收藏</span>
        <span class="empty-desc">这位卖家暂时没有收藏公开物品。</span>
        <span class="empty-btn" @click="router.push('/')">回首页逛逛</span>
      </div>
      <div v-else class="card-grid">
        <article v-for="item in favorites" :key="item.id" class="item-card" @click="openDetail(item.id)">
          <div v-if="item.image" class="card-thumb-wrap">
            <img :src="item.image" class="card-thumb" alt="物品图片" />
            <span v-if="(item.images ?? []).length" class="thumb-count">+{{ item.images.length }}</span>
          </div>
          <div class="card-top">
            <span class="badge">{{ item.category }}</span>
            <div class="price-block">
              <span class="price">¥{{ formatPrice(item.price) }}</span>
            </div>
          </div>
          <h3 class="card-title">{{ item.title }}</h3>
          <p class="card-desc">{{ item.description }}</p>
          <div class="card-footer">
            <span class="owner">{{ item.owner }}</span>
            <span class="campus-tag">{{ item.campus }}</span>
          </div>
        </article>
      </div>
    </section>

    <section v-if="activeTab === 'messages'">
      <div v-if="!profile.show_messages" class="inbox-empty">
        <p>这位卖家已隐藏留言。</p>
      </div>
      <div v-else-if="msgForbidden" class="inbox-empty">
        <p>留言暂时无法展示。</p>
      </div>
      <div v-else-if="messages.length === 0" class="empty-card">
        <span class="empty-title">还没有留言</span>
        <span class="empty-desc">这位卖家暂时没有对外发出留言。</span>
      </div>
      <div v-else class="profile-messages">
        <div v-for="m in messages" :key="m.id" class="message">
          <div class="message-head">
            <div class="message-id">
              <strong>{{ m.item_title || '物品' }}</strong>
              <span class="msg-time">{{ formatDate(m.created_at) }}</span>
            </div>
          </div>
          <p>{{ m.content }}</p>
        </div>
      </div>
    </section>
  </template>
</template>
