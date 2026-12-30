<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from './store/auth'
import { useItemStore } from './store/items'
import ErrorBoundary from './components/ErrorBoundary.vue'

const auth = useAuthStore()
const items = useItemStore()
const router = useRouter()
const menuOpen = ref(false)
const navOpen = ref(false)

function onUnauthorized() {
  auth.clearLocal()
}

onMounted(() => {
  document.addEventListener('click', closeAll)
  window.addEventListener('ce:unauthorized', onUnauthorized)
})

onUnmounted(() => {
  document.removeEventListener('click', closeAll)
  window.removeEventListener('ce:unauthorized', onUnauthorized)
})

function goHome() {
  items.resetFilters()
  closeNav()
  router.push('/')
}

function toggleMenu() {
  menuOpen.value = !menuOpen.value
}

function closeMenu() {
  menuOpen.value = false
}

function toggleNav() {
  navOpen.value = !navOpen.value
}

function closeNav() {
  navOpen.value = false
}

function closeAll() {
  menuOpen.value = false
  navOpen.value = false
}

async function logout() {
  closeAll()
  await auth.logout()
  router.push('/')
}
</script>

<template>
  <header class="site-header">
    <div class="header-inner">
      <RouterLink to="/" class="brand" @click="closeNav">广东技术师范大学 · 校园二手物品交换平台</RouterLink>
      <button
        class="hamburger"
        :class="{ 'is-open': navOpen }"
        @click.stop="toggleNav"
        aria-label="菜单"
      >
        <span></span><span></span><span></span>
      </button>
      <nav class="nav" :class="{ 'nav-open': navOpen }">
        <RouterLink to="/" @click.prevent="goHome">首页</RouterLink>
        <RouterLink to="/publish" @click="closeNav">发布物品</RouterLink>
        <RouterLink to="/favorites" @click="closeNav">我的收藏</RouterLink>
        <RouterLink to="/my" @click="closeNav">我的发布</RouterLink>
        <RouterLink to="/drafts" @click="closeNav">我的草稿</RouterLink>
        <template v-if="!auth.isLogin">
          <RouterLink to="/login" class="nav-login" @click="closeNav">登录</RouterLink>
        </template>
          <div v-else class="nav-user-box">
          <button class="nav-user" @click.stop="toggleMenu">
            {{ auth.nickname || auth.username }}
            <span class="caret">▾</span>
          </button>
          <div v-if="menuOpen" class="user-menu" @click.stop>
            <RouterLink to="/history" @click="closeMenu">最近浏览</RouterLink>
            <RouterLink to="/inbox" @click="closeMenu">留言箱</RouterLink>
            <RouterLink to="/profile" @click="closeMenu">修改资料</RouterLink>
            <RouterLink v-if="auth.isAdmin" to="/admin" @click="closeMenu">后台管理</RouterLink>
            <button class="menu-link" @click="logout">退出登录</button>
          </div>
        </div>
      </nav>
    </div>
  </header>
  <main class="container">
    <ErrorBoundary>
      <RouterView />
    </ErrorBoundary>
  </main>
  <footer class="site-footer">广东技术师范大学</footer>
</template>
