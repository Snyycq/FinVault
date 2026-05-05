<template>
  <div class="expense-view">
    <div class="header">
      <h2>支出配置</h2>
      <n-date-picker v-model:value="selectedMonth" type="month" @update:value="handleMonthChange" />
    </div>

    <n-spin :show="expenseStore.loading">
      <n-card>
        <div v-for="(category, key) in EXPENSE_CATEGORIES" :key="key" class="category-row">
          <span class="category-label">{{ category }}</span>
          <div class="items-container">
            <div v-for="(item, index) in getItemsByCategory(key as string)" :key="index" class="item-row">
              <n-input v-model:value="item.name" placeholder="名称（如：外卖）" style="flex: 1" />
              <n-input-number v-model:value="item.amount" :step="100" style="width: 150px; margin-left: 8px" />
              <n-button size="small" type="error" text @click="removeItem(key as string, index)">删除</n-button>
            </div>
            <n-button size="small" dashed @click="addItem(key as string)">+ 添加</n-button>
          </div>
        </div>

        <div style="margin-top: 16px; text-align: right">
          <span style="margin-right: 16px; color: #666">
            月支出合计: ¥{{ formatNumber(totalExpense) }}
          </span>
          <n-button type="primary" @click="handleSave" :loading="saving">保存</n-button>
        </div>
      </n-card>
    </n-spin>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { useExpenseStore } from '@/stores/expense'
import { EXPENSE_CATEGORIES } from '@/utils/constants'

const expenseStore = useExpenseStore()
const message = useMessage()
const saving = ref(false)

const now = new Date()
const selectedMonth = ref(new Date(now.getFullYear(), now.getMonth()).getTime())

interface ExpenseItem {
  category: string
  name: string
  amount: number
}

const items = ref<ExpenseItem[]>([])

function getMonthStr(timestamp: number) {
  const d = new Date(timestamp)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}

function getItemsByCategory(category: string) {
  return items.value.filter(item => item.category === category)
}

const totalExpense = computed(() =>
  items.value.reduce((sum, item) => sum + (item.amount || 0), 0)
)

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function addItem(category: string) {
  items.value.push({ category, name: '', amount: 0 })
}

function removeItem(category: string, index: number) {
  const categoryItems = items.value.filter(item => item.category === category)
  if (categoryItems[index]) {
    const globalIndex = items.value.indexOf(categoryItems[index])
    items.value.splice(globalIndex, 1)
  }
}

async function handleMonthChange() {
  await expenseStore.fetchByMonth(getMonthStr(selectedMonth.value))
  items.value = expenseStore.items.map(item => ({
    category: item.category,
    name: item.name,
    amount: item.amount,
  }))
}

async function handleSave() {
  saving.value = true
  try {
    const validItems = items.value.filter(item => item.name && item.amount > 0)
    await expenseStore.save(getMonthStr(selectedMonth.value), validItems)
    message.success('保存成功')
  } catch (e: any) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  handleMonthChange()
})
</script>

<style scoped>
.expense-view {
  max-width: 900px;
  margin: 0 auto;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.category-row {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}
.category-row:last-child {
  border-bottom: none;
}
.category-label {
  font-weight: bold;
  margin-bottom: 8px;
  display: block;
}
.items-container {
  padding-left: 16px;
}
.item-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}
</style>
