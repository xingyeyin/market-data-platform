<script setup>
import { nextTick, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { api } from '../api'

const items = ref([])
const selected = ref(null)
const days = ref(30)
const chartRef = ref(null)
let chart = null

async function loadItems() {
  const res = await api.items()
  items.value = res.data
  if (!selected.value && items.value.length) {
    selected.value = items.value[0].id
    loadChart()
  }
}

async function loadChart() {
  if (!selected.value) return
  const res = await api.prices(selected.value, days.value)
  const data = res.data
  await nextTick()
  chart = chart || echarts.init(chartRef.value)
  const points = data.points || []
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { top: 0, data: ['价格', 'MA5', 'MA20'] },
    grid: { left: 60, right: 20, top: 36, bottom: 30 },
    xAxis: { type: 'time' },
    yAxis: { type: 'value', scale: true },
    dataZoom: [{ type: 'inside' }],
    series: [
      {
        name: '价格',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: points.map((p) => [p.ts, p.price]),
        lineStyle: { width: 2 },
      },
      {
        name: 'MA5',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: points.map((p, i) => [p.ts, data.ma5[i]]),
        lineStyle: { width: 1, type: 'dashed' },
      },
      {
        name: 'MA20',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: points.map((p, i) => [p.ts, data.ma20[i]]),
        lineStyle: { width: 1, type: 'dashed' },
      },
    ],
  })
}

onMounted(() => {
  loadItems()
  window.addEventListener('resize', () => chart && chart.resize())
})
</script>

<template>
  <div class="card">
    <h3>行情走势</h3>
    <div class="form-row" style="margin-bottom: 12px">
      <select v-model="selected" @change="loadChart">
        <option v-for="item in items" :key="item.id" :value="item.id">{{ item.name }}</option>
      </select>
      <select v-model="days" @change="loadChart">
        <option :value="7">近 7 天</option>
        <option :value="30">近 30 天</option>
        <option :value="90">近 90 天</option>
      </select>
    </div>
    <div ref="chartRef" class="chart"></div>
  </div>
</template>
