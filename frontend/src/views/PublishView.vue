<script setup lang="ts">
import { reactive, ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api } from '../api'
import { useAuthStore } from '../store/auth'
import { CAMPUSES } from '../types'
import type { ItemPayload } from '../types'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const categories = ['教材书籍', '生活用品', '数码电子', '运动户外', '交通工具']
const conditions = ['全新', '九成新', '八成新', '有磨损']

const editingId = computed(() => {
  const id = Number(route.query.id)
  return Number.isFinite(id) && id > 0 ? id : null
})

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
  status: '在售',
})
const submitted = ref(false)
const error = ref('')
const lastCampus = ref('')

function isValidPrice(value: unknown): boolean {
  if (value === '' || value === null || value === undefined) return false
  const n = Number(value)
  return Number.isFinite(n) && n >= 0
}

function compressImage(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const img = new Image()
      img.onload = () => {
        const maxW = 640
        const scale = Math.min(1, maxW / img.width)
        const w = Math.round(img.width * scale)
        const h = Math.round(img.height * scale)
        const canvas = document.createElement('canvas')
        canvas.width = w
        canvas.height = h
        const ctx = canvas.getContext('2d')
        ctx?.drawImage(img, 0, 0, w, h)
        resolve(canvas.toDataURL('image/jpeg', 0.85))
      }
      img.onerror = reject
      img.src = String(reader.result)
    }
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

async function onPickImage(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  if (!file.type.startsWith('image/')) {
    error.value = '请选择图片格式的文件（如 JPG、PNG、GIF）'
    input.value = ''
    return
  }
  error.value = ''
  try {
    form.image = await compressImage(file)
  } catch {
    error.value = '图片读取失败，请换一张试试'
  }
}

function clearImage() {
  form.image = ''
}

onMounted(async () => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/publish')
    return
  }
  if (editingId.value) {
    try {
      const item = await api.getItem(editingId.value)
      form.title = item.title
      form.description = item.description
      form.category = item.category
      form.price = item.price
      form.original_price = item.original_price
      form.campus = item.campus
      form.condition = item.condition
      form.contact = item.contact
      form.owner = item.owner
      form.image = item.image
      form.status = item.status
    } catch (e) {
      error.value = e instanceof Error ? e.message : '加载失败'
    }
    return
  }
  // 新建时带出本人上次发布的校区作为默认，提示同一卖家物品在同一校区。
  try {
    const mine = await api.listItems({ owner: auth.username })
    if (mine.length > 0) {
      form.campus = mine[0].campus
      lastCampus.value = mine[0].campus
    }
  } catch {
    // 拉取本人记录失败时沿用默认校区，不阻塞发布表单。
  }
})

function validateForPublish(): boolean {
  if (!form.title.trim()) {
    error.value = '请填写物品标题'
    return false
  }
  if (!isValidPrice(form.price)) {
    error.value = '二手价需为不小于 0 的数字'
    return false
  }
  if (!form.contact.trim()) {
    error.value = '请填写联系方式'
    return false
  }
  if (!form.description.trim()) {
    error.value = '请填写物品描述'
    return false
  }
  if (form.original_price !== '' && form.original_price !== null && form.original_price !== undefined && !isValidPrice(form.original_price)) {
    error.value = '原价需为不小于 0 的数字'
    return false
  }
  return true
}

async function persist(status: string, redirect: (id: number) => string) {
  form.owner = auth.username
  form.status = status
  if (editingId.value) {
    const updated = await api.updateItem(editingId.value, form)
    submitted.value = true
    router.push(redirect(updated.id))
  } else {
    const created = await api.createItem(form)
    submitted.value = true
    router.push(redirect(created.id))
  }
}

async function submit() {
  error.value = ''
  if (!validateForPublish()) return
  try {
    await persist('在售', (id) => `/item/${id}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '发布失败'
  }
}

async function saveDraft() {
  error.value = ''
  try {
    await persist('草稿', () => '/drafts')
  } catch (e) {
    error.value = e instanceof Error ? e.message : '草稿保存失败'
  }
}
</script>

<template>
  <section class="publish-wrap">
    <div class="publish-card">
      <h1>{{ editingId ? '修改闲置物品' : '发布闲置物品' }}</h1>
      <p v-if="submitted" class="hint">保存成功，正在跳转…</p>
      <p v-if="error" class="hint error">{{ error }}</p>

      <form class="form" @submit.prevent="submit">
        <label><span class="label-text">物品标题 <span class="required">*</span></span>
          <input v-model="form.title" class="search-input" maxlength="100" />
        </label>
        <label>分类
          <select v-model="form.category" class="category-select">
            <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
          </select>
        </label>
        <label><span class="label-text">二手价（元） <span class="required">*</span></span>
          <input v-model.number="form.price" type="number" min="0" step="1" class="search-input" />
        </label>
        <label>原价（元）
          <input v-model.number="form.original_price" type="number" min="0" step="1" class="search-input" />
        </label>
        <label>所在校区
          <select v-model="form.campus" class="category-select">
            <option v-for="c in CAMPUSES" :key="c" :value="c">{{ c }}</option>
          </select>
          <span v-if="lastCampus" class="campus-hint">已沿用你上次发布的 {{ lastCampus }}</span>
        </label>
        <label>成色
          <select v-model="form.condition" class="category-select">
            <option v-for="c in conditions" :key="c" :value="c">{{ c }}</option>
          </select>
        </label>
        <label><span class="label-text">联系方式 <span class="required">*</span></span>
          <input v-model="form.contact" class="search-input" maxlength="50" />
        </label>
        <label>物品图片（仅支持图片格式）
          <input type="file" accept="image/*" class="file-input" @change="onPickImage" />
        </label>
        <div v-if="form.image" class="img-preview-wrap">
          <img :src="form.image" class="img-preview" alt="物品图片" />
          <button type="button" class="btn" @click="clearImage">移除图片</button>
        </div>
        <label><span class="label-text">物品描述 <span class="required">*</span></span>
          <textarea v-model="form.description" rows="4" class="search-input" maxlength="1000"></textarea>
        </label>
        <div class="form-actions">
          <button type="button" class="btn draft-btn" @click="saveDraft">保存草稿</button>
          <button type="submit" class="btn primary submit-btn">{{ editingId ? '保存修改' : '提交发布' }}</button>
        </div>
      </form>
    </div>
  </section>
</template>
