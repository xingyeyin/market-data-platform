<script setup>
import { ref } from 'vue'
import { api } from '../api'

const days = ref(30)

function download(fmt) {
  window.open(api.exportUrl(fmt, days.value), '_blank')
}
</script>

<template>
  <div class="card">
    <h3>报表导出</h3>
    <div class="form-row">
      <select v-model="days">
        <option :value="7">近 7 天</option>
        <option :value="30">近 30 天</option>
        <option :value="90">近 90 天</option>
      </select>
      <button class="btn primary" @click="download('csv')">导出 CSV</button>
      <button class="btn primary" @click="download('xlsx')">导出 Excel (XLSX)</button>
    </div>
    <p style="margin-top: 14px; color: #6b7280; font-size: 12px">
      导出内容：全部启用标的的价格明细（时间、价格、涨跌幅、成交量）与 MA5/MA20 均线；Excel 另附汇总 Sheet。
    </p>
  </div>
</template>
