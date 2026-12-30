<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const form = reactive({ username: '', password: '' })
const error = ref('')
const submitting = ref(false)

async function submit() {
  error.value = ''
  if (!form.username.trim()) {
    error.value = '请填写用户名'
    return
  }
  if (!form.password) {
    error.value = '请填写密码'
    return
  }
  if (form.password.length < 6) {
    error.value = '密码至少 6 位'
    return
  }
  submitting.value = true
  try {
    await auth.login(form.username.trim(), form.password)
    const redirect = (route.query.redirect as string) || '/'
    router.push(redirect)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '登录失败'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <section class="login-wrap">
    <div class="login-card">
      <h1>登录 / 注册</h1>
      <p class="hint">首次填写的用户名会自动注册，已注册账号直接校验密码登录。</p>
      <p class="hint">示范账号：demo，密码 demo12345</p>
      <p v-if="error" class="hint error">{{ error }}</p>

      <form class="form" @submit.prevent="submit">
        <label>用户名
          <input v-model="form.username" class="search-input" maxlength="30" />
        </label>
        <label>密码
          <input v-model="form.password" type="password" class="search-input" maxlength="64" />
        </label>
        <button type="submit" class="btn primary" :disabled="submitting">
          {{ submitting ? '请稍候…' : '登录 / 注册' }}
        </button>
      </form>
    </div>
  </section>
</template>
