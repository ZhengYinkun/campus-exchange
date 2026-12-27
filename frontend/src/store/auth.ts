/** 登录态：用户名与 token 本地保存，启动时校验有效性。 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api, saveSession, clearSession, getUsername, getToken } from '../api'

export const useAuthStore = defineStore('auth', () => {
  const username = ref(getUsername())
  const nickname = ref('')
  const isLogin = computed(() => !!username.value)

  async function login(name: string, password: string) {
    const res = await api.account(name, password)
    saveSession(res.token, res.username)
    username.value = res.username
    nickname.value = res.nickname || res.username
  }

  async function logout() {
    try {
      await api.logout()
    } catch {
      // 退出时后端会话失效也清空本地状态
    }
    clearSession()
    username.value = ''
    nickname.value = ''
  }

  async function restore() {
    if (!getToken()) return
    try {
      const me = await api.me()
      username.value = me.username
      nickname.value = me.nickname || me.username
    } catch {
      clearSession()
      username.value = ''
      nickname.value = ''
    }
  }

  function applyProfile(data: { username: string; nickname: string }) {
    username.value = data.username
    nickname.value = data.nickname || data.username
  }

  return { username, nickname, isLogin, login, logout, restore, applyProfile }
})
