<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const auth = useAuthStore()

const form = reactive({
  nickname: '',
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
  showFavorites: true,
  showMessages: true,
})
const submitted = ref(false)
const error = ref('')
const saving = ref(false)

onMounted(() => {
  if (!auth.isLogin) {
    router.push('/login?redirect=/profile')
    return
  }
  form.nickname = auth.nickname || auth.username
  form.showFavorites = auth.showFavorites
  form.showMessages = auth.showMessages
})

async function submit() {
  error.value = ''
  submitted.value = false
  if (!form.nickname.trim()) {
    error.value = '昵称不能为空'
    return
  }
  if (form.newPassword && form.newPassword.length < 6) {
    error.value = '新密码至少 6 位'
    return
  }
  if (form.newPassword && form.newPassword !== form.confirmPassword) {
    error.value = '两次输入的新密码不一致'
    return
  }
  saving.value = true
  try {
    const payload: {
      nickname?: string
      old_password?: string
      new_password?: string
      show_favorites?: boolean
      show_messages?: boolean
    } = {}
    if (form.nickname.trim() !== (auth.nickname || auth.username)) {
      payload.nickname = form.nickname.trim()
    }
    if (form.newPassword) {
      if (!form.oldPassword) {
        error.value = '修改密码需填写旧密码'
        saving.value = false
        return
      }
      payload.old_password = form.oldPassword
      payload.new_password = form.newPassword
    }
    payload.show_favorites = form.showFavorites
    payload.show_messages = form.showMessages
    const res = await api.updateProfile(payload)
    auth.applyProfile(res)
    submitted.value = true
    form.oldPassword = ''
    form.newPassword = ''
    form.confirmPassword = ''
  } catch (e) {
    error.value = e instanceof Error ? e.message : '保存失败'
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="publish-wrap">
    <div class="publish-card">
      <h1>修改资料</h1>
      <p v-if="submitted" class="hint">资料已保存。</p>
      <p v-if="error" class="hint error">{{ error }}</p>

      <form class="form" @submit.prevent="submit">
        <label>个人昵称
          <input v-model="form.nickname" class="search-input" maxlength="30" />
        </label>
        <label>账号（不可修改）
          <input class="search-input" :value="auth.username" disabled />
        </label>
        <div class="form-divider">修改密码（留空则不修改）</div>
        <label>旧密码
          <input v-model="form.oldPassword" type="password" class="search-input" maxlength="64" />
        </label>
        <label>新密码
          <input v-model="form.newPassword" type="password" class="search-input" maxlength="64" />
        </label>
        <label>确认新密码
          <input v-model="form.confirmPassword" type="password" class="search-input" maxlength="64" />
        </label>
        <div class="form-divider">主页隐私</div>
        <label class="checkbox-line">
          <input type="checkbox" v-model="form.showFavorites" />
          在主页展示我的收藏
        </label>
        <label class="checkbox-line">
          <input type="checkbox" v-model="form.showMessages" />
          在主页展示我的留言
        </label>
        <button type="submit" class="btn primary" :disabled="saving">
          {{ saving ? '保存中…' : '保存修改' }}
        </button>
      </form>
    </div>
  </section>
</template>
