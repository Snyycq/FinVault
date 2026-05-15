import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

interface AssetItem {
  category: string
  name: string
  amount: number
}

interface WealthSnapshot {
  id: number
  snapshot_date: string
  total_wealth: number
  notes: string | null
  asset_items: (AssetItem & { id: number; snapshot_id: number })[]
}

export const useWealthStore = defineStore('wealth', () => {
  const snapshots = ref<WealthSnapshot[]>([])
  const loading = ref(false)

  async function fetch() {
    loading.value = true
    try {
      const res = await axios.get('/api/wealth/')
      snapshots.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function create(data: { snapshot_date: string; notes?: string; asset_items: AssetItem[] }) {
    const res = await axios.post('/api/wealth/', data)
    snapshots.value.unshift(res.data)
    return res.data
  }

  async function remove(id: number) {
    await axios.delete(`/api/wealth/${id}`)
    snapshots.value = snapshots.value.filter(s => s.id !== id)
  }

  async function update(id: number, data: { notes?: string; asset_items: AssetItem[] }) {
    const res = await axios.put(`/api/wealth/${id}`, data)
    const index = snapshots.value.findIndex(s => s.id === id)
    if (index !== -1) {
      snapshots.value[index] = res.data
    }
    return res.data
  }

  return { snapshots, loading, fetch, create, remove, update }
})
