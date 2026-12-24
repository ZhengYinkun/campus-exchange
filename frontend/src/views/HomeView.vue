<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import ReactStatsWidget from '../widget/ReactStatsWidget.vue'

const store = useItemStore()
const router = useRouter()
const categories = ['', '教材书籍', '生活用品', '数码电子', '运动户外', '交通工具']

onMounted(() => {
  store.fetchItems()
})

function search() {
  store.fetchItems()
}

function openDetail(id: number) {
  router.push(`/item/${id}`)
}
</script>

<template>
  <section class="hero">
    <h1>闲置物品，校内流转</h1>
    <p>发布与寻找教材、数码、生活用品，同学之间直接交易。</p>
  </section>

  <ReactStatsWidget
    :total="store.items.length"
    :favorite-count="store.favoriteCount"
    :avg-price="store.avgPrice"
  />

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
    <button class="btn primary" @click="search">搜索</button>
  </section>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
  <p v-else-if="store.items.length === 0" class="hint">暂无符合条件的物品。</p>

  <div v-else class="card-grid">
    <article v-for="item in store.items" :key="item.id" class="item-card" @click="openDetail(item.id)">
      <div class="card-top">
        <span class="badge">{{ item.category }}</span>
        <span class="price">¥{{ item.price }}</span>
      </div>
      <h3 class="card-title">{{ item.title }}</h3>
      <p class="card-desc">{{ item.description }}</p>
      <div class="card-footer">
        <span class="owner">{{ item.owner }}</span>
        <span class="condition">{{ item.condition }}</span>
      </div>
    </article>
  </div>
</template>
