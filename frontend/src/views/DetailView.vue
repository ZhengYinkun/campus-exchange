<script setup lang="ts">
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import { useAuthStore } from '../store/auth'
import { useItemStore } from '../store/items'
import { formatPrice } from '../types'
import { toast } from '../toast'
import type { Item, Message } from '../types'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const store = useItemStore()
const item = ref<Item | null>(null)
const messages = ref<Message[]>([])
const content = ref('')
const error = ref('')
const sending = ref(false)
const preview = ref(false)
const activeIndex = ref(0)
const replyTo = ref<Message | null>(null)
const reportOpen = ref(false)
const reportReason = ref('商品描述不符')
const reportDetail = ref('')
const reporting = ref(false)
const itemId = computed(() => Number(route.params.id))

const gallery = computed(() => {
  if (!item.value) return []
  return [item.value.image, ...(item.value.images ?? [])].filter(Boolean)
})

function closePreview() {
  preview.value = false
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') {
    closePreview()
    reportOpen.value = false
  }
}

const REPORT_REASONS = ['商品描述不符', '虚假交易', '违禁物品', '联系方式违规', '其他']

const PLACEHOLDER =
  'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"><rect width="100%25" height="100%25" fill="%23eef1f6"/><text x="50%25" y="50%25" fill="%239aa4b2" text-anchor="middle" dy=".3em">暂无图片</text></svg>'
const broken = ref<Set<number>>(new Set())

function markBroken(idx: number) {
  broken.value = new Set([...broken.value, idx])
}

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}

async function loadItem() {
  item.value = await api.getItem(itemId.value)
  messages.value = await api.listMessages(itemId.value)
  activeIndex.value = 0
  replyTo.value = null
}

function setReply(m: Message) {
  replyTo.value = m
  content.value = ''
}

function cancelReply() {
  replyTo.value = null
  content.value = ''
}

async function sendMessage() {
  if (!auth.isLogin || !content.value.trim() || sending.value) return
  sending.value = true
  try {
    await api.addMessage(itemId.value, content.value.trim(), replyTo.value?.id ?? null)
    content.value = ''
    replyTo.value = null
    messages.value = await api.listMessages(itemId.value)
  } catch (e) {
    toast(e instanceof Error ? e.message : '留言失败，请稍后再试')
  } finally {
    sending.value = false
  }
}

async function submitReport() {
  if (!item.value || reporting.value) return
  reporting.value = true
  try {
    await api.submitReport(item.value.id, reportReason.value, reportDetail.value.trim())
    toast('举报已提交，管理员会尽快处理', 'success')
    reportOpen.value = false
    reportDetail.value = ''
  } catch (e) {
    toast(e instanceof Error ? e.message : '提交举报失败')
  } finally {
    reporting.value = false
  }
}

function isOwnMessage(m: Message) {
  return auth.isLogin && (m.sender === auth.nickname || m.sender === auth.username)
}

async function removeMessage(m: Message) {
  if (!confirm('确定删除这条留言吗？')) return
  try {
    await api.deleteMessage(m.id)
    messages.value = await api.listMessages(itemId.value)
  } catch (e) {
    toast(e instanceof Error ? e.message : '删除失败，请稍后再试')
  }
}

async function favorite() {
  if (!item.value) return
  try {
    const updated = await store.toggleFavorite(item.value.id)
    item.value = { ...item.value, favorite: updated.favorite }
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败，请稍后再试')
  }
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
        <div v-if="gallery.length" class="gallery">
          <img
            :src="broken.has(activeIndex) ? PLACEHOLDER : gallery[activeIndex]"
            class="detail-img zoomable"
            alt="物品图片"
            @error="markBroken(activeIndex)"
            @click="preview = true"
          />
          <div v-if="gallery.length > 1" class="gallery-thumbs">
            <img
              v-for="(img, idx) in gallery"
              :key="idx"
              :src="img"
              class="thumb"
              :class="{ 'thumb-active': idx === activeIndex }"
              @click="activeIndex = idx"
            />
          </div>
        </div>
        <div v-else class="img-placeholder">暂无图片</div>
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
          <span v-if="auth.isLogin">联系方式：{{ item.contact || '未填写' }}</span>
          <span v-else class="login-tip-inline">登录后查看联系方式</span>
          <span>浏览：{{ item.views }} 次</span>
          <span>发布时间：{{ formatDate(item.created_at) }}</span>
        </div>
        <div class="detail-actions">
          <button v-if="auth.isLogin" class="btn" @click="favorite">
            {{ item.favorite ? '★ 已收藏' : '☆ 收藏' }}
          </button>
          <button v-if="auth.isLogin" class="btn" @click="reportOpen = true">举报物品</button>
        </div>
      </div>

      <section class="messages">
        <h2>留言咨询（{{ messages.length }}）</h2>
        <div v-for="m in messages" :key="m.id" class="message" :class="{ 'message-reply': m.reply_to }">
          <div class="message-head">
            <div class="message-id">
              <strong>{{ m.sender }}</strong>
              <span class="msg-time">{{ formatDate(m.created_at) }}</span>
            </div>
            <div class="message-actions">
              <button v-if="auth.isLogin" class="msg-reply-btn" @click="setReply(m)">回复</button>
              <button v-if="isOwnMessage(m)" class="msg-del" @click="removeMessage(m)">删除</button>
            </div>
          </div>
          <p v-if="m.reply_sender" class="reply-quote">回复 {{ m.reply_sender }}：{{ m.reply_content }}</p>
          <p>{{ m.content }}</p>
        </div>

        <div v-if="auth.isLogin" class="message-form">
          <div class="sender-line">昵称：{{ auth.nickname || auth.username }}</div>
          <div v-if="replyTo" class="reply-bar">
            回复 @{{ replyTo.sender }}
            <button type="button" class="msg-del" @click="cancelReply">取消</button>
          </div>
          <textarea v-model="content" placeholder="想说的话…" class="search-input" rows="2"></textarea>
          <button class="btn primary" :disabled="!content.trim() || sending" @click="sendMessage">
            {{ sending ? '发送中…' : '发送留言' }}
          </button>
        </div>
        <div v-else class="login-tip">
          <p class="hint">登录后即可留言咨询</p>
          <button class="btn primary" @click="goLogin">去登录</button>
        </div>
      </section>
    </section>

    <div v-if="preview && gallery.length" class="image-lightbox" @click.self="closePreview">
      <img :src="broken.has(activeIndex) ? PLACEHOLDER : gallery[activeIndex]" class="lightbox-img" alt="大图预览" />
      <button class="lightbox-close" aria-label="关闭" @click="closePreview">×</button>
    </div>

    <div v-if="reportOpen" class="modal-mask" @click.self="reportOpen = false">
      <div class="modal">
        <h2>举报物品</h2>
        <label>举报原因
          <select v-model="reportReason" class="category-select">
            <option v-for="r in REPORT_REASONS" :key="r" :value="r">{{ r }}</option>
          </select>
        </label>
        <label>补充说明
          <textarea v-model="reportDetail" rows="3" class="search-input" maxlength="300" placeholder="可补充具体问题，便于管理员核实"></textarea>
        </label>
        <div class="form-actions">
          <button class="btn" @click="reportOpen = false">取消</button>
          <button class="btn primary" :disabled="reporting" @click="submitReport">
            {{ reporting ? '提交中…' : '提交举报' }}
          </button>
        </div>
      </div>
    </div>
  </template>
</template>
