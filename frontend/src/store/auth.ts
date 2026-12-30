/** 登录态：用户名、角色与 token 本地保存，启动时校验有效性。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api, saveSession, clearSession, getUsername, getToken } from '../api'

export const useAuthStore = defineStore('auth', () => {
  const username = ref(getUsername())
  const nickname = ref('')
  const role = ref('user')
  const showFavorites = ref(true)
  const showMessages = ref(true)
  const initialized = ref(false)
  const isLogin = computed(() => !!username.value)
  const isAdmin = computed(() => role.value === 'admin')

  async function login(name: string, password: string) {
    const res = await api.account(name, password)
    saveSession(res.token, res.username)
    username.value = res.username
    nickname.value = res.nickname || res.username
    role.value = res.role || 'user'
    showFavorites.value = res.show_favorites ?? true
    showMessages.value = res.show_messages ?? true
    initialized.value = true
  }

  function clearLocal() {
    clearSession()
    username.value = ''
    nickname.value = ''
    role.value = 'user'
    showFavorites.value = true
    showMessages.value = true
  }

  async function logout() {
    try {
      await api.logout()
    } catch {
      // 退出时后端会话失效也清空本地状态
    }
    clearLocal()
  }

  async function restore() {
    if (!getToken()) {
      initialized.value = true
      return
    }
    try {
      const me = await api.me()
      username.value = me.username
      nickname.value = me.nickname || me.username
      role.value = me.role || 'user'
      showFavorites.value = me.show_favorites ?? true
      showMessages.value = me.show_messages ?? true
    } catch {
      clearSession()
      username.value = ''
      nickname.value = ''
      role.value = 'user'
      showFavorites.value = true
      showMessages.value = true
    } finally {
      initialized.value = true
    }
  }

  function applyProfile(data: {
    username: string
    nickname: string
    role?: string
    show_favorites?: boolean
    show_messages?: boolean
  }) {
    username.value = data.username
    nickname.value = data.nickname || data.username
    role.value = data.role || 'user'
    showFavorites.value = data.show_favorites ?? true
    showMessages.value = data.show_messages ?? true
  }

  return {
    username, nickname, role, showFavorites, showMessages, initialized,
    isLogin, isAdmin, login, logout, restore, applyProfile, clearLocal,
  }
})
