<script setup lang="ts">
/**
 * Vue3 侧的适配组件：使用 veaury 把 React 的 StatsBoard 挂进当前页面。
 * 跨框架数据通过 props 传入，事件通过回调回传。
 */
import { applyReactInVue } from 'veaury'
import StatsBoard from './StatsBoard'

const ReactStatsBoard = applyReactInVue(StatsBoard)

defineProps<{
  total: number
  favoriteCount: number
  campusCounts: Record<string, number>
}>()

const emit = defineEmits<{
  (e: 'totalClick'): void
  (e: 'favoriteClick'): void
  (e: 'campusClick', campus: string): void
}>()

function handleCampus(campus: string) {
  emit('campusClick', campus)
}
</script>

<template>
  <ReactStatsBoard
    :total="total"
    :favoriteCount="favoriteCount"
    :campusCounts="campusCounts"
    :onTotalClick="() => emit('totalClick')"
    :onFavoriteClick="() => emit('favoriteClick')"
    :onCampusClick="handleCampus"
  />
</template>
