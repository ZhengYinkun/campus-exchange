<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import { useItemStore } from '../store/items'
import { api } from '../api'
import { formatPrice } from '../types'

const router = useRouter()
const auth = useAuthStore()
const store = useItemStore()
const removing = ref<number | null>(null)

onMounted(async () => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/drafts')
    return
  }
  await store.fetchDrafts()
})

function editDraft(id: number) {
  router.push(`/publish?id=${id}`)
}

async function removeDraft(id: number) {
  if (!confirm('确定删除这篇草稿吗？')) return
  removing.value = id
  try {
    await api.deleteItem(id)
    store.removeLocalItem(id)
  } catch (e) {
    alert(e instanceof Error ? e.message : '删除失败')
  } finally {
    removing.value = null
  }
}
</script>

<template>
  <section class="publish">
    <h1>我的草稿</h1>
    <p v-if="store.loading" class="hint">加载中…</p>
    <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
    <p v-else-if="store.draftItems.length === 0" class="hint">还没有保存的草稿，去发布页面写一件吧。</p>

    <div v-else class="card-grid">
      <article v-for="item in store.draftItems" :key="item.id" class="item-card">
        <img v-if="item.image" :src="item.image" class="card-thumb" alt="物品图片" />
        <div class="card-top">
          <span class="badge">{{ item.category || '未分类' }}</span>
          <div class="price-block">
            <span class="price">¥{{ formatPrice(item.price) }}</span>
            <span v-if="item.original_price > 0" class="original-price">原价 ¥{{ formatPrice(item.original_price) }}</span>
          </div>
        </div>
        <h3 class="card-title">{{ item.title || '未命名草稿' }}</h3>
        <p class="card-desc">{{ item.description || '暂无描述' }}</p>
        <div class="card-footer">
          <span class="owner">{{ item.owner }}</span>
          <span class="campus-tag">{{ item.campus || '未选校区' }}</span>
          <span class="condition">{{ item.condition }}</span>
        </div>
        <div class="my-actions">
          <button class="btn" @click="editDraft(item.id)">继续编辑</button>
          <button class="btn" :disabled="removing === item.id" @click="removeDraft(item.id)">
            {{ removing === item.id ? '删除中…' : '删除' }}
          </button>
        </div>
      </article>
    </div>
  </section>
</template>
