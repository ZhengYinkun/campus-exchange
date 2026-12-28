<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import { formatPrice, type Item } from '../types'

const route = useRoute()
const router = useRouter()

const owner = decodeURIComponent(String(route.params.owner ?? ''))
const items = ref<Item[]>([])
const loading = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    items.value = await api.listItems({ owner })
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openDetail(id: number) {
  router.push(`/item/${id}`)
}

function formatDate(iso: string) {
  return iso ? iso.slice(0, 10) : ''
}
</script>

<template>
  <section class="hero">
    <h1>{{ owner }} 的主页</h1>
    <p>该卖家发布的全部在架物品如下。</p>
  </section>

  <p v-if="loading" class="hint">加载中…</p>
  <p v-else-if="error" class="hint error">{{ error }}</p>
  <button v-else-if="items.length === 0" class="empty-card" @click="router.push('/')">
    <span class="empty-title">暂时没有在架物品</span>
    <span class="empty-desc">这位卖家目前还没有上架可交易的物品</span>
    <span class="empty-btn">回首页逛逛</span>
  </button>

  <div v-else class="card-grid">
    <article v-for="item in items" :key="item.id" class="item-card" @click="openDetail(item.id)">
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
</template>
