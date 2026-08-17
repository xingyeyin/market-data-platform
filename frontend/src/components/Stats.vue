<script setup>
import { nextTick, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
import { api } from '../api'

const data = ref({ items: [], anomalies: [] })
const chartRef = ref(null)
let chart = null

async function load() {
  const res = await api.summary(30)
  data.value = res.data
  await nextTick()
  chart = chart || echarts.init(chartRef.value)
  const items = data.value.items || []
  chart.setOption({
    tooltip: {},
    grid: { left: 120, right: 30, top: 20, bottom: 30 },
    xAxis: { type: 'value', name: '波动率%' },
    yAxis: { type: 'category', data: items.map((i) => i.item_name).reverse() },
    series: [
      {
        type: 'bar',
        data: items.map((i) => i.volatility || 0).reverse(),
        itemStyle: { color: '#2563eb' },
      },
    ],
  })
}

onMounted(() => {
  load()
  window.addEventListener('resize', () => chart && chart.resize())
})
</script>

<template>
  <div class="card">
    <h3>标的波动率（30 日，% · 标准差度量）</h3>
    <div ref="chartRef" class="chart-sm"></div>
  </div>

  <div class="card">
    <h3>异常预警（3σ 偏离检测，共 {{ data.anomalies.length }} 条）</h3>
    <div v-if="data.anomalies.length">
      <div class="anomaly" v-for="(a, i) in data.anomalies" :key="i">
        <strong>{{ a.item_name }}</strong> · {{ dayjs(a.ts).format('YYYY-MM-DD HH:mm') }} ·
        价格 {{ a.price }} · z-score {{ a.zscore }}<br />
        <span style="font-size: 12px; color: #6b7280">{{ a.reason }}</span>
      </div>
    </div>
    <div v-else class="empty">近 30 天未检测到明显异常</div>
  </div>
</template>
