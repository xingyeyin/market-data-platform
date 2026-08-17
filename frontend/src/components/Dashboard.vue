<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
import { api } from '../api'

const stats = ref({ items: [], total_items: 0, points: 0, anomalies: [] })
const logs = ref([])
const chartRef = ref(null)
let chart = null

function renderTrend() {
  if (!chartRef.value) return
  chart = chart || echarts.init(chartRef.value)
  const list = stats.value.items || []
  const top = list.slice(0, 5)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { top: 0 },
    grid: { left: 50, right: 20, top: 36, bottom: 30 },
    xAxis: { type: 'time' },
    yAxis: { type: 'value', scale: true },
    series: top.map((item) => ({
      name: item.item_name,
      type: 'line',
      smooth: true,
      showSymbol: false,
      data: [],
    })),
  })
}

async function load() {
  const [s, l] = await Promise.all([api.summary(30), api.logs(8)])
  stats.value = s.data
  logs.value = l.data
  renderTrend()
}

onMounted(() => {
  load()
  window.addEventListener('resize', () => chart && chart.resize())
})

onUnmounted(() => {
  window.removeEventListener('resize', () => chart && chart.resize())
  chart && chart.dispose()
})
</script>

<template>
  <div>
    <div class="grid4">
      <div class="stat">
        <div class="label">采集标的</div>
        <div class="value">{{ stats.total_items }}</div>
      </div>
      <div class="stat">
        <div class="label">30 天价格点数</div>
        <div class="value">{{ stats.points }}</div>
      </div>
      <div class="stat">
        <div class="label">30 天异常预警</div>
        <div class="value red">{{ stats.anomalies.length }}</div>
      </div>
      <div class="stat">
        <div class="label">最近采集</div>
        <div class="value" style="font-size: 15px">{{ logs[0]?.finished_at || '--' }}</div>
      </div>
    </div>

    <div class="card">
      <h3>近 30 日标的价格走势（前 5 个标的）</h3>
      <div ref="chartRef" class="chart"></div>
    </div>

    <div class="grid4" style="grid-template-columns: 1fr 1fr">
      <div class="card">
        <h3>标的最新价与涨跌</h3>
        <table>
          <thead>
            <tr>
              <th>标的</th>
              <th>市场</th>
              <th>最新价</th>
              <th>7 日涨跌</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in stats.items" :key="item.item_id">
              <td>{{ item.item_name }}</td>
              <td>{{ item.market }}</td>
              <td>{{ item.latest ?? '--' }}</td>
              <td :class="item.change_7d >= 0 ? 'green' : 'red'">
                {{ item.change_7d == null ? '--' : item.change_7d + '%' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="card">
        <h3>采集日志</h3>
        <div v-if="logs.length" class="log-line" v-for="log in logs" :key="log.id">
          [{{ log.status }}] {{ log.source }} · 插入 {{ log.items_count }} 条 · {{ log.message }} ·
          {{ dayjs(log.finished_at || log.started_at).format('MM-DD HH:mm') }}
        </div>
        <div v-else class="empty">暂无采集记录，请到「采集标的」页手动触发</div>
      </div>
    </div>
  </div>
</template>
