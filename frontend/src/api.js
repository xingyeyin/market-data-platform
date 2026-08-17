import axios from 'axios'

const http = axios.create({ baseURL: '/api', timeout: 20000 })

export const api = {
  health: () => http.get('/health'),
  sources: () => http.get('/sources'),
  items: (params) => http.get('/items', { params }),
  createItem: (data) => http.post('/items', data),
  updateItem: (id, data) => http.patch(`/items/${id}`, data),
  deleteItem: (id) => http.delete(`/items/${id}`),
  collect: (source) => http.post('/collect', null, { params: { source } }),
  prices: (itemId, days) => http.get('/prices', { params: { item_id: itemId, days } }),
  summary: (days) => http.get('/stats/summary', { params: { days } }),
  logs: (limit) => http.get('/stats/logs', { params: { limit } }),
  exportUrl: (fmt, days) => `/api/reports/export?fmt=${fmt}&days=${days}`,
}
