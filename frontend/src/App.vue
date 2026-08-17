<script setup>
import { ref } from 'vue'
import Dashboard from './components/Dashboard.vue'
import Items from './components/Items.vue'
import History from './components/History.vue'
import Stats from './components/Stats.vue'
import Reports from './components/Reports.vue'

const tabs = [
  { key: 'dashboard', label: '数据看板' },
  { key: 'items', label: '采集标的' },
  { key: 'history', label: '行情走势' },
  { key: 'stats', label: '统计分析' },
  { key: 'reports', label: '报表导出' },
]

const active = ref('dashboard')
</script>

<template>
  <div class="app">
    <div class="topbar">
      <div>
        <h1>行情数据采集分析平台</h1>
        <div class="sub">自动数据采集 · 清洗入库 · 趋势分析 · 异常预警 · 报表导出</div>
      </div>
      <div class="tabs">
        <button
          v-for="t in tabs"
          :key="t.key"
          class="tab"
          :class="{ active: active === t.key }"
          @click="active = t.key"
        >
          {{ t.label }}
        </button>
      </div>
    </div>

    <Dashboard v-show="active === 'dashboard'" />
    <Items v-show="active === 'items'" />
    <History v-show="active === 'history'" />
    <Stats v-show="active === 'stats'" />
    <Reports v-show="active === 'reports'" />
  </div>
</template>
