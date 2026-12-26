<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { CAMPUSES } from '../types'
import type { ItemPayload } from '../types'

const router = useRouter()
const categories = ['教材书籍', '生活用品', '数码电子', '运动户外', '交通工具']
const conditions = ['全新', '九成新', '八成新', '有磨损']

const form = reactive<ItemPayload>({
  title: '',
  description: '',
  category: categories[0],
  price: 0,
  original_price: 0,
  campus: CAMPUSES[1],
  condition: conditions[1],
  owner: '',
  contact: '',
  image: '',
  favorite: false,
  status: '在售',
})
const submitted = ref(false)
const error = ref('')

function isValidPrice(value: unknown): boolean {
  if (value === '' || value === null || value === undefined) return false
  const n = Number(value)
  return Number.isFinite(n) && n >= 0
}

async function submit() {
  error.value = ''
  if (!form.title.trim()) {
    error.value = '请填写物品标题'
    return
  }
  if (!form.owner.trim()) {
    error.value = '请填写卖家昵称'
    return
  }
  if (!isValidPrice(form.price)) {
    error.value = '二手价需为不小于 0 的数字'
    return
  }
  if (form.original_price !== '' && form.original_price !== null && form.original_price !== undefined && !isValidPrice(form.original_price)) {
    error.value = '原价需为不小于 0 的数字'
    return
  }
  try {
    const created = await api.createItem(form)
    submitted.value = true
    router.push(`/item/${created.id}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '发布失败'
  }
}
</script>

<template>
  <section class="publish">
    <h1>发布闲置物品</h1>
    <p v-if="submitted" class="hint">发布成功，正在跳转…</p>
    <p v-if="error" class="hint error">{{ error }}</p>

    <form class="form" @submit.prevent="submit">
      <label>物品标题
        <input v-model="form.title" class="search-input" maxlength="100" />
      </label>
      <label>分类
        <select v-model="form.category" class="category-select">
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <label>二手价（元）
        <input v-model.number="form.price" type="number" min="0" step="1" class="search-input" />
      </label>
      <label>原价（元）
        <input v-model.number="form.original_price" type="number" min="0" step="1" class="search-input" />
      </label>
      <label>所在校区
        <select v-model="form.campus" class="category-select">
          <option v-for="c in CAMPUSES" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <label>成色
        <select v-model="form.condition" class="category-select">
          <option v-for="c in conditions" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <label>卖家昵称
        <input v-model="form.owner" class="search-input" maxlength="30" />
      </label>
      <label>联系方式
        <input v-model="form.contact" class="search-input" maxlength="50" />
      </label>
      <label>物品描述
        <textarea v-model="form.description" rows="4" class="search-input" maxlength="1000"></textarea>
      </label>
      <button type="submit" class="btn primary">提交发布</button>
    </form>
  </section>
</template>
