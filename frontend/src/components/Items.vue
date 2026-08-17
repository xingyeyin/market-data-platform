<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const items = ref([])
const sources = ref([])
const collecting = ref(false)
const message = ref('')

const form = ref({ source_id: null, name: '', code: '', market: '' })

async function load() {
  const [i, s] = await Promise.all([api.items(), api.sources()])
  items.value = i.data
  sources.value = s.data
  if (!form.value.source_id && sources.value.length) form.value.source_id = sources.value[0].id
}

async function add() {
  if (!form.value.name || !form.value.code) {
    message.value = '请填写标的名称与代码'
    return
  }
  await api.createItem({ ...form.value })
  form.value.name = ''
  form.value.code = ''
  form.value.market = ''
  message.value = '标的已添加'
  load()
}

async function toggle(item) {
  await api.updateItem(item.id, { enabled: !item.enabled })
  load()
}

async function remove(item) {
  if (!confirm(`确认删除「${item.name}」及其全部行情数据？`)) return
  await api.deleteItem(item.id)
  load()
}

async function collect() {
  collecting.value = true
  message.value = '采集中，请稍候…'
  try {
    const res = await api.collect()
    message.value = `采集完成：${res.data.message}`
  } finally {
    collecting.value = false
    load()
  }
}

onMounted(load)
</script>

<template>
  <div class="card">
    <h3>新增采集标的</h3>
    <div class="form-row">
      <select v-model="form.source_id">
        <option v-for="s in sources" :key="s.id" :value="s.id">{{ s.name }}</option>
      </select>
      <input v-model="form.name" placeholder="标的名称，如 AWP | 二西莫夫" style="width: 240px" />
      <input v-model="form.code" placeholder="代码 / market_hash_name，如 110022" style="width: 260px" />
      <input v-model="form.market" placeholder="市场，如 CS2 饰品 / 基金净值" style="width: 160px" />
      <button class="btn primary" @click="add">添加</button>
      <button class="btn" :disabled="collecting" @click="collect">
        {{ collecting ? '采集中…' : '立即采集' }}
      </button>
    </div>
    <div v-if="message" style="margin-top: 8px; color: #2563eb; font-size: 12px">{{ message }}</div>
  </div>

  <div class="card">
    <h3>标的列表（共 {{ items.length }} 个）</h3>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>标的名称</th>
          <th>代码</th>
          <th>数据源</th>
          <th>市场</th>
          <th>最新价</th>
          <th>状态</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in items" :key="item.id">
          <td>{{ item.id }}</td>
          <td>{{ item.name }}</td>
          <td>{{ item.code }}</td>
          <td>{{ sources.find((s) => s.id === item.source_id)?.name || item.source_id }}</td>
          <td>{{ item.market }}</td>
          <td>{{ item.latest_price ?? '--' }}</td>
          <td>
            <span class="pill" :class="item.enabled ? 'on' : 'off'">{{ item.enabled ? '采集中' : '已停用' }}</span>
          </td>
          <td>
            <button class="btn sm" @click="toggle(item)">{{ item.enabled ? '停用' : '启用' }}</button>
            <button class="btn sm danger" @click="remove(item)">删除</button>
          </td>
        </tr>
        <tr v-if="!items.length">
          <td colspan="8" class="empty">暂无标的，请先添加</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
