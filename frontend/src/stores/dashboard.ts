import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

interface SummaryCards {
  total_wealth: number
  monthly_income: number
  monthly_necessary_expense: number
  monthly_wants_expense: number
  monthly_expense: number
  savings_rate: number
}

interface AssetCategory {
  category: string
  label: string
  total: number
  percentage: number
}

interface WealthTrendPoint {
  date: string
  total_wealth: number
}

interface IncomeCategory {
  category: string
  label: string
  total: number
  percentage: number
}

interface ExpenseCategory {
  category: string
  label: string
  total: number
  percentage: number
}

interface DashboardData {
  summary: SummaryCards
  asset_composition: AssetCategory[]
  wealth_trend: WealthTrendPoint[]
  income_composition: IncomeCategory[]
  expense_composition: ExpenseCategory[]
  last_update_time: string | null
}

export const useDashboardStore = defineStore('dashboard', () => {
  const data = ref<DashboardData | null>(null)
  const loading = ref(false)

  async function fetch() {
    loading.value = true
    try {
      const res = await axios.get('/api/dashboard/')
      data.value = res.data
    } finally {
      loading.value = false
    }
  }

  return { data, loading, fetch }
})
