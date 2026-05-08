import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

interface ExpenseItem {
  id?: number
  category: string
  expense_type: 'necessary' | 'wants'
  name: string
  amount: number
  year_month?: string
}

export const useExpenseStore = defineStore('expense', () => {
  const items = ref<ExpenseItem[]>([])
  const months = ref<string[]>([])
  const loading = ref(false)

  async function fetchMonths() {
    const res = await axios.get('/api/expense/')
    months.value = res.data
  }

  async function fetchByMonth(yearMonth: string) {
    loading.value = true
    try {
      const res = await axios.get(`/api/expense/${yearMonth}`)
      items.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function save(yearMonth: string, items: ExpenseItem[]) {
    const res = await axios.put(`/api/expense/${yearMonth}`, items)
    return res.data
  }

  return { items, months, loading, fetchMonths, fetchByMonth, save }
})
