<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import { useItemStore } from '../store/items'
import { api } from '../api'
import { formatPrice } from '../types'
import { toast } from '../toast'

const router = useRouter()
const auth = useAuthStore()
const store = useItemStore()
const removing = ref<number | null>(null)
const changing = ref<number | null>(null)

onMounted(async () => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/my')
    return
  }
  await store.fetchMyItems(auth.username)
})

function editItem(id: number) {
  router.push(`/publish?id=${id}`)
}

function goPublish() {
  router.push('/publish')
}

async function removeItem(id: number) {
  if (!confirm('确定删除这件物品吗？')) return
  removing.value = id
  try {
    await api.deleteItem(id)
    store.removeLocalItem(id)
  } catch (e) {
    toast(e instanceof Error ? e.message : '删除失败')
  } finally {
    removing.value = null
  }
}

async function changeStatus(id: number, status: string) {
  changing.value = id
  try {
    await store.setStatus(id, status)
    toast('状态已更新', 'success')
  } catch (e) {
    toast(e instanceof Error ? e.message : '操作失败')
  } finally {
    changing.value = null
  }
}
</script>

<template>
  <section class="hero">
    <h1>我的发布</h1>
    <p>我发布的物品集中在这里，可继续编辑或下架。</p>
    <p v-if="store.loading" class="hint">加载中…</p>
    <p v-else-if="store.error" class="hint error">{{ store.error }}</p>
    <button v-else-if="store.myItems.length === 0" class="empty-card" @click="goPublish">
      <span class="empty-title">还没有发布物品</span>
      <span class="empty-desc">去发布页面上架一件闲置物品吧</span>
      <span class="empty-btn">去发布</span>
    </button>

    <div v-else class="card-grid">
      <article v-for="item in store.myItems" :key="item.id" class="item-card">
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
          <span class="status-tag" :class="`status-${item.status}`">{{ item.status }}</span>
        </div>
        <div class="my-actions">
          <button class="fav-chip action-chip" @click="editItem(item.id)">修改</button>
          <template v-if="item.status === '在售'">
            <button class="fav-chip action-chip" :disabled="changing === item.id" @click="changeStatus(item.id, '已售出')">
              标记售出
            </button>
            <button class="fav-chip action-chip" :disabled="changing === item.id" @click="changeStatus(item.id, '已下架')">
              下架
            </button>
          </template>
          <button v-else class="fav-chip action-chip" :disabled="changing === item.id" @click="changeStatus(item.id, '在售')">
            重新上架
          </button>
          <button class="fav-chip action-chip" :disabled="removing === item.id" @click="removeItem(item.id)">
            {{ removing === item.id ? '删除中…' : '删除' }}
          </button>
        </div>
      </article>
    </div>
  </section>
</template>
