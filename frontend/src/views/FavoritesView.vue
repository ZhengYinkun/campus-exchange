<script setup lang="ts">
import { onMounted, onUnmounted, computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import { useAuthStore } from '../store/auth'
import { CAMPUSES, SORT_OPTIONS, formatPrice } from '../types'
import { toast } from '../toast'

const store = useItemStore()
const auth = useAuthStore()
const router = useRouter()
const categories = ['', '教材书籍', '生活用品', '数码电子', '运动户外', '交通工具']
const campusOptions = ['', ...CAMPUSES]

const isPriceCustom = computed(() => store.sort === 'price_custom')

const ROWS = 5
const CARD_MIN_WIDTH = 260
const GAP = 18

const gridEl = ref<HTMLElement | null>(null)
const columns = ref(1)
const page = ref(1)

const pageSize = computed(() => ROWS * columns.value)
const totalPages = computed(() => Math.max(1, Math.ceil(store.filteredFavorites.length / pageSize.value)))
const pagedItems = computed(() =>
  store.filteredFavorites.slice((page.value - 1) * pageSize.value, page.value * pageSize.value),
)

let ro: ResizeObserver | null = null

function measure() {
  const el = gridEl.value
  if (!el) return
  const width = el.clientWidth
  if (width <= 0) return
  const cols = Math.max(1, Math.floor((width + GAP) / (CARD_MIN_WIDTH + GAP)))
  columns.value = cols
}

function ensureObserver() {
  if (typeof ResizeObserver === 'undefined' || !gridEl.value) return
  if (!ro) ro = new ResizeObserver(measure)
  ro.disconnect()
  ro.observe(gridEl.value)
}

watch(gridEl, (el) => {
  if (el) {
    measure()
    ensureObserver()
  }
})

watch(
  () => store.filteredFavorites.length,
  () => {
    requestAnimationFrame(() => {
      measure()
      ensureObserver()
    })
  },
  { flush: 'post' },
)

watch(totalPages, (tp) => {
  if (page.value > tp) page.value = tp
})

let searchTimer: number | undefined
watch(
  () => store.keyword,
  () => {
    window.clearTimeout(searchTimer)
    searchTimer = window.setTimeout(() => {
      page.value = 1
      store.fetchFavorites()
    }, 300)
  },
)

onMounted(() => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/favorites')
    return
  }
  store.fetchFavorites()
})

onUnmounted(() => {
  ro?.disconnect()
  window.clearTimeout(searchTimer)
})

function search() {
  page.value = 1
}

function onSortChange() {
  if (!isPriceCustom.value) {
    store.setPriceRange('', '')
  }
  store.fetchFavorites()
  page.value = 1
}

async function onToggleFav(item: { id: number }) {
  try {
    await store.toggleFavorite(item.id)
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败，请稍后再试')
  }
}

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
</script>

<template>
  <section class="hero">
    <h1>我的收藏</h1>
    <p>收藏的物品集中在这里，可按关键词、分类、校区和价格筛选排序。</p>
  </section>

  <section class="toolbar">
    <input
      v-model="store.keyword"
      class="search-input"
      placeholder="搜索标题或描述"
      @keyup.enter="search"
    />
    <select v-model="store.category" class="category-select" @change="search">
      <option v-for="c in categories" :key="c" :value="c">
        {{ c || '全部分类' }}
      </option>
    </select>
    <select v-model="store.campus" class="category-select" @change="search">
      <option v-for="c in campusOptions" :key="c" :value="c">
        {{ c || '全部校区' }}
      </option>
    </select>
    <select v-model="store.sort" class="category-select" @change="onSortChange">
      <option v-for="opt in SORT_OPTIONS" :key="opt.value" :value="opt.value">
        {{ opt.label }}
      </option>
    </select>
    <template v-if="isPriceCustom">
      <input
        v-model.number="store.minPrice"
        class="search-input price-range"
        type="number"
        min="0"
        placeholder="最低价"
        @keyup.enter="search"
      />
      <input
        v-model.number="store.maxPrice"
        class="search-input price-range"
        type="number"
        min="0"
        placeholder="最高价"
        @keyup.enter="search"
      />
    </template>
    <button class="btn primary" @click="search">搜索</button>
  </section>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
  <button v-else-if="store.filteredFavorites.length === 0" class="empty-card" @click="goHome">
    <span class="empty-title">还没有收藏的物品</span>
    <span class="empty-desc">去逛逛首页，挑一件喜欢的物品收藏起来</span>
    <span class="empty-btn">去逛逛</span>
  </button>

  <div v-else ref="gridEl" class="card-grid">
    <article
      v-for="item in pagedItems"
      :key="item.id"
      class="item-card"
      :class="{ 'card-off': item.status !== '在售' }"
      @click="openDetail(item.id)"
    >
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
      <div class="card-actions">
        <button class="fav-chip fav-chip-on" @click.stop="onToggleFav(item)">★ 已收藏</button>
        <span v-if="item.status !== '在售'" class="off-tag">{{ item.status }}</span>
      </div>
    </article>
  </div>

  <nav v-if="totalPages > 1" class="pagination">
    <button class="btn" :disabled="page === 1" @click="page--">上一页</button>
    <button
      v-for="p in totalPages"
      :key="p"
      class="btn"
      :class="{ 'page-current': p === page }"
      @click="page = p"
    >
      {{ p }}
    </button>
    <button class="btn" :disabled="page === totalPages" @click="page++">下一页</button>
  </nav>
</template>
