<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from './store/auth'
import { useItemStore } from './store/items'

const auth = useAuthStore()
const items = useItemStore()
const router = useRouter()

onMounted(() => {
  auth.restore()
})

function goHome() {
  items.resetFilters()
  router.push('/')
}

async function logout() {
  await auth.logout()
  router.push('/')
}
</script>

<template>
  <header class="site-header">
    <div class="header-inner">
      <RouterLink to="/" class="brand">广东技术师范大学 · 校园二手物品交换平台</RouterLink>
      <nav class="nav">
        <RouterLink to="/" @click.prevent="goHome">首页</RouterLink>
        <RouterLink to="/publish">发布物品</RouterLink>
        <RouterLink to="/favorites">我的收藏</RouterLink>
        <RouterLink v-if="auth.isLogin" to="/my">我的发布</RouterLink>
        <RouterLink v-if="!auth.isLogin" to="/login">登录</RouterLink>
        <template v-else>
          <span class="nav-user">{{ auth.username }}</span>
          <button class="nav-link-btn" @click="logout">退出</button>
        </template>
      </nav>
    </div>
  </header>
  <main class="container">
    <RouterView />
  </main>
  <footer class="site-footer">广东技术师范大学</footer>
</template>
