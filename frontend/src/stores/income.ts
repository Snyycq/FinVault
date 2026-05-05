import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

interface IncomeItem {
  id?: number
  category: string
  name: string
  amount: number
  year_month?: string
}

export const useIncomeStore = defineStore('income', () => {
  const items = ref<IncomeItem[]>([])
  const months = ref<string[]>([])
  const loading = ref(false)

  async function fetchMonths() {
    const res = await axios.get('/api/income/')
    months.value = res.data
  }

  async function fetchByMonth(yearMonth: string) {
    loading.value = true
    try {
      const res = await axios.get(`/api/income/${yearMonth}`)
      items.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function save(yearMonth: string, items: IncomeItem[]) {
    const res = await axios.put(`/api/income/${yearMonth}`, items)
    return res.data
  }

  return { items, months, loading, fetchMonths, fetchByMonth, save }
})
