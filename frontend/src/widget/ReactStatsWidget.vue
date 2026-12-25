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
</script>

<template>
  <ReactStatsBoard :total="total" :favoriteCount="favoriteCount" :campusCounts="campusCounts" />
</template>
