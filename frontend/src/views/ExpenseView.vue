<template>
  <div class="expense-view">
    <div class="header">
      <h2>支出管理</h2>
      <div class="header-actions">
        <n-button @click="showCategoryManager = true">管理分类</n-button>
        <n-date-picker v-model:value="selectedMonth" type="month" @update:value="handleMonthChange" />
      </div>
    </div>

    <n-spin :show="expenseStore.loading || categoryStore.loading">
      <n-card>
        <!-- Tab 切换 -->
        <n-tabs v-model:value="activeTab" type="line" animated>
          <n-tab-pane name="necessary" tab="必要支出">
            <div v-for="(item, index) in necessaryItems" :key="index" class="item-row">
              <n-select
                v-model:value="item.category"
                :options="categoryOptions"
                placeholder="选择分类"
                style="width: 150px"
              />
              <n-input v-model:value="item.name" placeholder="名称（如：房租）" style="flex: 1; margin: 0 8px" />
              <n-input-number v-model:value="item.amount" :step="100" style="width: 150px" />
              <n-button size="small" type="error" text @click="removeNecessaryItem(index)">删除</n-button>
            </div>
            <n-button dashed @click="addNecessaryItem" style="margin-top: 12px">+ 添加必要支出</n-button>
            <div class="tab-total">必要支出合计: ¥{{ formatNumber(totalNecessary) }}</div>
          </n-tab-pane>

          <n-tab-pane name="wants" tab="想要支出">
            <div v-for="(item, index) in wantsItems" :key="index" class="item-row">
              <n-select
                v-model:value="item.category"
                :options="categoryOptions"
                placeholder="选择分类"
                style="width: 150px"
              />
              <n-input v-model:value="item.name" placeholder="名称（如：电影）" style="flex: 1; margin: 0 8px" />
              <n-input-number v-model:value="item.amount" :step="100" style="width: 150px" />
              <n-button size="small" type="error" text @click="removeWantsItem(index)">删除</n-button>
            </div>
            <n-button dashed @click="addWantsItem" style="margin-top: 12px">+ 添加想要支出</n-button>
            <div class="tab-total">想要支出合计: ¥{{ formatNumber(totalWants) }}</div>
          </n-tab-pane>
        </n-tabs>

        <div style="margin-top: 16px; text-align: right">
          <span style="margin-right: 16px; color: #666">
            月支出合计: ¥{{ formatNumber(totalExpense) }}
          </span>
          <n-button type="primary" @click="handleSave" :loading="saving">保存</n-button>
        </div>
      </n-card>
    </n-spin>

    <!-- 分类管理弹窗 -->
    <n-modal v-model:show="showCategoryManager" title="管理支出分类" preset="card" style="max-width: 500px">
      <div v-for="cat in categoryStore.expenseCategories" :key="cat.id" class="category-item">
        <span>{{ cat.name }}</span>
        <n-button size="small" type="error" text @click="handleDeleteCategory(cat.id)">删除</n-button>
      </div>

      <n-divider />

      <div class="add-category-form">
        <n-input v-model:value="newCategoryName" placeholder="输入分类名称（如: 餐饮）" style="flex: 1; margin-right: 8px" />
        <n-button type="primary" @click="handleAddCategory" :loading="addingCategory">添加</n-button>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useMessage } from 'naive-ui'
import { useExpenseStore } from '@/stores/expense'
import { useCategoryStore } from '@/stores/category'

const expenseStore = useExpenseStore()
const categoryStore = useCategoryStore()
const message = useMessage()
const saving = ref(false)
const showCategoryManager = ref(false)
const addingCategory = ref(false)
const activeTab = ref('necessary')

const now = new Date()
const selectedMonth = ref(new Date(now.getFullYear(), now.getMonth()).getTime())

interface ExpenseItem {
  category: string
  expense_type: 'necessary' | 'wants'
  name: string
  amount: number
}

const necessaryItems = ref<ExpenseItem[]>([])
const wantsItems = ref<ExpenseItem[]>([])

const newCategoryName = ref('')

const categoryOptions = computed(() =>
  categoryStore.expenseCategories.map(cat => ({
    label: cat.name,
    value: cat.code,
  }))
)

function getMonthStr(timestamp: number) {
  const d = new Date(timestamp)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}

const totalNecessary = computed(() =>
  necessaryItems.value.reduce((sum, item) => sum + (item.amount || 0), 0)
)

const totalWants = computed(() =>
  wantsItems.value.reduce((sum, item) => sum + (item.amount || 0), 0)
)

const totalExpense = computed(() => totalNecessary.value + totalWants.value)

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function addNecessaryItem() {
  necessaryItems.value.push({ category: '', expense_type: 'necessary', name: '', amount: 0 })
}

function addWantsItem() {
  wantsItems.value.push({ category: '', expense_type: 'wants', name: '', amount: 0 })
}

function removeNecessaryItem(index: number) {
  necessaryItems.value.splice(index, 1)
}

function removeWantsItem(index: number) {
  wantsItems.value.splice(index, 1)
}

async function handleMonthChange() {
  await expenseStore.fetchByMonth(getMonthStr(selectedMonth.value))
  necessaryItems.value = expenseStore.items
    .filter(item => item.expense_type === 'necessary')
    .map(item => ({
      category: item.category,
      expense_type: 'necessary' as const,
      name: item.name,
      amount: item.amount,
    }))
  wantsItems.value = expenseStore.items
    .filter(item => item.expense_type === 'wants')
    .map(item => ({
      category: item.category,
      expense_type: 'wants' as const,
      name: item.name,
      amount: item.amount,
    }))
}

async function handleSave() {
  saving.value = true
  try {
    const allItems = [
      ...necessaryItems.value.filter(item => item.name && item.amount > 0 && item.category),
      ...wantsItems.value.filter(item => item.name && item.amount > 0 && item.category),
    ]
    await expenseStore.save(getMonthStr(selectedMonth.value), allItems)
    message.success('保存成功')
  } catch (e: any) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

function generateCategoryCode(name: string): string {
  const timestamp = Date.now().toString(36)
  const random = Math.random().toString(36).substring(2, 6)
  return `${name.substring(0, 10)}_${timestamp}${random}`
}

async function handleAddCategory() {
  if (!newCategoryName.value.trim()) {
    message.warning('请输入分类名称')
    return
  }

  addingCategory.value = true
  try {
    const code = generateCategoryCode(newCategoryName.value.trim())
    await categoryStore.create({
      code: code,
      name: newCategoryName.value.trim(),
      type: 'expense',
    })
    newCategoryName.value = ''
    message.success('添加成功')
  } catch (e: any) {
    message.error('添加失败: ' + (e.response?.data?.detail || '未知错误'))
  } finally {
    addingCategory.value = false
  }
}

async function handleDeleteCategory(id: number) {
  try {
    await categoryStore.remove(id)
    message.success('删除成功')
  } catch (e: any) {
    message.error('删除失败')
  }
}

onMounted(async () => {
  await categoryStore.fetchAll()
  await handleMonthChange()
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

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.item-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  gap: 8px;
}

.tab-total {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
  text-align: right;
  color: #666;
}

.category-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.category-item:last-child {
  border-bottom: none;
}

.add-category-form {
  display: flex;
  align-items: center;
}

/* 暗色主题适配 */
:global(.dark) .tab-total {
  border-top-color: #3a3a3a;
  color: #a0a0a0;
}

:global(.dark) .category-item {
  border-bottom-color: #3a3a3a;
}
</style>
