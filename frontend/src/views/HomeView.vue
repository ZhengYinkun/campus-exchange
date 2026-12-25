<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '../store/items'
import ReactStatsWidget from '../widget/ReactStatsWidget.vue'
import { CAMPUSES } from '../types'

const store = useItemStore()
const router = useRouter()
const categories = ['', '教材书籍', '生活用品', '数码电子', '运动户外', '交通工具']
const campusOptions = ['', ...CAMPUSES]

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
    <p>教材、数码、生活用品校内流转，闲置物品直接发布与淘换，同学之间当面联系交易。</p>
  </section>

  <ReactStatsWidget
    :total="store.items.length"
    :favoriteCount="store.favoriteCount"
    :campusCounts="store.campusCounts"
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
    <select v-model="store.campus" class="category-select" @change="search">
      <option v-for="c in campusOptions" :key="c" :value="c">
        {{ c || '全部校区' }}
      </option>
    </select>
    <button class="btn primary" @click="search">搜索</button>
  </section>

  <p v-if="store.loading" class="hint">加载中…</p>
  <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
  <p v-else-if="store.filteredItems.length === 0" class="hint">暂无符合条件的物品。</p>

  <div v-else class="card-grid">
    <article v-for="item in store.filteredItems" :key="item.id" class="item-card" @click="openDetail(item.id)">
      <div class="card-top">
        <span class="badge">{{ item.category }}</span>
        <div class="price-block">
          <span class="price">¥{{ item.price }}</span>
          <span v-if="item.original_price > 0" class="original-price">原价 ¥{{ item.original_price }}</span>
        </div>
      </div>
      <h3 class="card-title">{{ item.title }}</h3>
      <p class="card-desc">{{ item.description }}</p>
      <div class="card-footer">
        <span class="owner">{{ item.owner }}</span>
        <span class="campus-tag">{{ item.campus }}</span>
        <span class="condition">{{ item.condition }}</span>
      </div>
    </article>
  </div>
</template>
