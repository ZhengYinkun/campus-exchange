<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import { useAuthStore } from '../store/auth'

const store = useItemStore()
const auth = useAuthStore()
const router = useRouter()

onMounted(() => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/inbox')
    return
  }
  store.fetchInbox()
})

const mineMessages = computed(() => store.inboxMessages.filter((m) => m.mine))
const receivedMessages = computed(() => store.inboxMessages.filter((m) => !m.mine))

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}

function openDetail(id: number) {
  router.push(`/item/${id}`)
}

function goHome() {
  router.push('/')
}

function goPublish() {
  router.push('/publish')
}
</script>

<template>
  <section class="hero">
    <h1>留言箱</h1>
    <p>我发出的留言，以及我物品下收到的留言都汇总在这里。</p>
  </section>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
  <div v-else-if="store.inboxMessages.length === 0" class="empty-card">
    <span class="empty-title">还没有留言</span>
    <span class="empty-desc">去物品详情页留言咨询，或先发布一件物品，相关记录会显示在这里</span>
    <span class="empty-actions">
      <button class="btn" @click="goHome">去逛逛</button>
      <button class="btn primary" @click="goPublish">去发布</button>
    </span>
  </div>

  <template v-else>
    <div class="inbox-columns">
    <section class="inbox-group">
      <h2 class="inbox-group-title">发布的留言（{{ mineMessages.length }}）</h2>
      <div v-if="mineMessages.length === 0" class="inbox-empty">
        <p>还没有发出留言，去物品详情页咨询看看</p>
        <button class="btn" @click="goHome">去逛逛</button>
      </div>
      <ul v-else class="inbox-list">
        <li v-for="m in mineMessages" :key="m.id" class="inbox-item" @click="openDetail(m.item_id)">
          <div class="inbox-main">
            <strong>{{ m.item_title }}</strong>
            <p>{{ m.content }}</p>
            <span v-if="m.reply_sender" class="top-meta">回复 {{ m.reply_sender }}：{{ m.reply_content }}</span>
          </div>
          <div class="inbox-side">
            <span class="top-meta">发布 · {{ m.sender }}</span>
            <span class="msg-time">{{ formatDate(m.created_at) }}</span>
          </div>
        </li>
      </ul>
    </section>

    <section class="inbox-group">
      <h2 class="inbox-group-title">收到的留言（{{ receivedMessages.length }}）</h2>
      <div v-if="receivedMessages.length === 0" class="inbox-empty">
        <p>还没有收到留言，先发布一件物品试试</p>
        <button class="btn primary" @click="goPublish">去发布</button>
      </div>
      <ul v-else class="inbox-list">
        <li v-for="m in receivedMessages" :key="m.id" class="inbox-item" @click="openDetail(m.item_id)">
          <div class="inbox-main">
            <strong>{{ m.item_title }}</strong>
            <p>{{ m.content }}</p>
            <span v-if="m.reply_sender" class="top-meta">回复 {{ m.reply_sender }}：{{ m.reply_content }}</span>
          </div>
          <div class="inbox-side">
            <span class="top-meta">收到 · {{ m.sender }}</span>
            <span class="msg-time">{{ formatDate(m.created_at) }}</span>
          </div>
        </li>
      </ul>
    </section>
    </div>
  </template>
</template>
