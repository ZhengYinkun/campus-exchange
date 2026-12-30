<script setup lang="ts">
import { ref, onErrorCaptured } from 'vue'

const hasError = ref(false)
const message = ref('')

onErrorCaptured((err) => {
  hasError.value = true
  message.value = err instanceof Error ? err.message : '页面出现异常'
  return false
})

function reload() {
  hasError.value = false
  message.value = ''
  window.location.reload()
}
</script>

<template>
  <div v-if="hasError" class="error-boundary">
    <h2>页面加载出错</h2>
    <p class="top-meta">{{ message }}</p>
    <button class="btn primary" @click="reload">刷新重试</button>
  </div>
  <slot v-else />
</template>
