import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

interface Category {
  id: number
  code: string
  name: string
  type: 'income' | 'expense'
  sort_order: number
  is_active: boolean
}

export const useCategoryStore = defineStore('category', () => {
  const categories = ref<Category[]>([])
  const loading = ref(false)

  const incomeCategories = computed(() =>
    categories.value.filter(c => c.type === 'income' && c.is_active)
  )

  const expenseCategories = computed(() =>
    categories.value.filter(c => c.type === 'expense' && c.is_active)
  )

  async function fetchAll() {
    loading.value = true
    try {
      const res = await axios.get('/api/categories/')
      categories.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function create(data: { code: string; name: string; type: string; sort_order?: number }) {
    const res = await axios.post('/api/categories/', data)
    categories.value.push(res.data)
    return res.data
  }

  async function update(id: number, data: { name?: string; sort_order?: number; is_active?: boolean }) {
    const res = await axios.put(`/api/categories/${id}`, data)
    const index = categories.value.findIndex(c => c.id === id)
    if (index !== -1) {
      categories.value[index] = res.data
    }
    return res.data
  }

  async function remove(id: number) {
    await axios.delete(`/api/categories/${id}`)
    const index = categories.value.findIndex(c => c.id === id)
    if (index !== -1) {
      categories.value[index].is_active = false
    }
  }

  return {
    categories,
    loading,
    incomeCategories,
    expenseCategories,
    fetchAll,
    create,
    update,
    remove,
  }
})
