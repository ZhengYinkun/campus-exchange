<script setup lang="ts">
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import { useAuthStore } from '../store/auth'
import { useItemStore } from '../store/items'
import { formatPrice } from '../types'
import type { Item, Message } from '../types'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const store = useItemStore()
const item = ref<Item | null>(null)
const messages = ref<Message[]>([])
const content = ref('')
const error = ref('')
const preview = ref(false)
const itemId = computed(() => Number(route.params.id))

function closePreview() {
  preview.value = false
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') closePreview()
}

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}

async function loadItem() {
  item.value = await api.getItem(itemId.value)
  messages.value = await api.listMessages(itemId.value)
}

async function sendMessage() {
  if (!auth.isLogin || !content.value.trim()) return
  await api.addMessage(itemId.value, auth.nickname || auth.username, content.value.trim())
  content.value = ''
  messages.value = await api.listMessages(itemId.value)
}

function isOwnMessage(m: Message) {
  return auth.isLogin && (m.sender === auth.nickname || m.sender === auth.username)
}

async function removeMessage(m: Message) {
  if (!confirm('确定删除这条留言吗？')) return
  await api.deleteMessage(m.id)
  messages.value = await api.listMessages(itemId.value)
}

async function favorite() {
  if (!item.value) return
  const updated = await store.toggleFavorite(item.value.id)
  item.value = { ...item.value, favorite: updated.favorite }
}

function goLogin() {
  router.push(`/login?redirect=/item/${itemId.value}`)
}

function goUser(owner: string) {
  router.push(`/user/${encodeURIComponent(owner)}`)
}

onMounted(async () => {
  window.addEventListener('keydown', onKeydown)
  try {
    await loadItem()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  }
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <p v-if="error" class="hint error">{{ error }}</p>
  <template v-else-if="item">
    <section class="detail">
      <div class="detail-main">
        <img
          v-if="item.image"
          :src="item.image"
          class="detail-img zoomable"
          alt="物品图片"
          @click="preview = true"
        />
        <div class="card-top">
          <span class="badge">{{ item.category }}</span>
          <div class="price-block">
            <span class="price">¥{{ formatPrice(item.price) }}</span>
            <span v-if="item.original_price > 0" class="original-price">原价 ¥{{ formatPrice(item.original_price) }}</span>
          </div>
        </div>
        <h1>{{ item.title }}</h1>
        <p class="desc">{{ item.description }}</p>
        <div class="meta">
          <span>校区：{{ item.campus }}</span>
          <span>成色：{{ item.condition }}</span>
          <span>卖家：<button class="owner-link" @click="goUser(item.owner)">{{ item.owner }}</button></span>
          <span>联系方式：{{ item.contact }}</span>
          <span>浏览：{{ item.views }} 次</span>
          <span>发布时间：{{ formatDate(item.created_at) }}</span>
        </div>
        <button v-if="auth.isLogin" class="btn" @click="favorite">
          {{ item.favorite ? '★ 已收藏' : '☆ 收藏' }}
        </button>
      </div>

      <section class="messages">
        <h2>留言咨询（{{ messages.length }}）</h2>
        <div v-for="m in messages" :key="m.id" class="message">
          <div class="message-head">
            <strong>{{ m.sender }}</strong>
            <button v-if="isOwnMessage(m)" class="msg-del" @click="removeMessage(m)">删除</button>
          </div>
          <p>{{ m.content }}</p>
        </div>

        <div v-if="auth.isLogin" class="message-form">
          <div class="sender-line">昵称：{{ auth.nickname || auth.username }}</div>
          <textarea v-model="content" placeholder="想说的话…" class="search-input" rows="2"></textarea>
          <button class="btn primary" :disabled="!content.trim()" @click="sendMessage">发送留言</button>
        </div>
        <div v-else class="login-tip">
          <p class="hint">登录后即可留言咨询</p>
          <button class="btn primary" @click="goLogin">去登录</button>
        </div>
      </section>
    </section>

    <div v-if="preview && item.image" class="image-lightbox" @click.self="closePreview">
      <img :src="item.image" class="lightbox-img" alt="大图预览" />
      <button class="lightbox-close" aria-label="关闭" @click="closePreview">×</button>
    </div>
  </template>
</template>
