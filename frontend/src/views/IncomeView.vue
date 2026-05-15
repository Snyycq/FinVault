<template>
  <div class="income-view">
    <div class="header">
      <h2>收入管理</h2>
      <div class="header-actions">
        <n-button @click="showCategoryManager = true">管理分类</n-button>
        <n-date-picker v-model:value="selectedMonth" type="month" @update:value="handleMonthChange" />
      </div>
    </div>

    <n-spin :show="incomeStore.loading || categoryStore.loading">
      <n-card>
        <div v-for="(item, index) in items" :key="index" class="item-row">
          <n-select
            v-model:value="item.category"
            :options="categoryOptions"
            placeholder="选择分类"
            style="width: 150px"
          />
          <n-input v-model:value="item.name" placeholder="名称（如：基本工资）" style="flex: 1; margin: 0 8px" />
          <n-input-number v-model:value="item.amount" :step="100" style="width: 150px" />
          <n-button size="small" type="error" text @click="removeItem(index)">删除</n-button>
        </div>

        <n-button dashed @click="addItem" style="margin-top: 12px">+ 添加收入</n-button>

        <div style="margin-top: 16px; text-align: right">
          <span style="margin-right: 16px; color: #666">
            月收入合计: ¥{{ formatNumber(totalIncome) }}
          </span>
          <n-button type="primary" @click="handleSave" :loading="saving">保存</n-button>
        </div>
      </n-card>
    </n-spin>

    <!-- 分类管理弹窗 -->
    <n-modal v-model:show="showCategoryManager" title="管理收入分类" preset="card" style="max-width: 500px">
      <div v-for="cat in categoryStore.incomeCategories" :key="cat.id" class="category-item">
        <span>{{ cat.name }} ({{ cat.code }})</span>
        <n-button size="small" type="error" text @click="handleDeleteCategory(cat.id)">删除</n-button>
      </div>

      <n-divider />

      <div class="add-category-form">
        <n-input v-model:value="newCategory.code" placeholder="英文代码 (如: salary)" style="width: 150px; margin-right: 8px" />
        <n-input v-model:value="newCategory.name" placeholder="中文名称 (如: 工资)" style="width: 150px; margin-right: 8px" />
        <n-button type="primary" @click="handleAddCategory" :loading="addingCategory">添加</n-button>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useMessage } from 'naive-ui'
import { useIncomeStore } from '@/stores/income'
import { useCategoryStore } from '@/stores/category'

const incomeStore = useIncomeStore()
const categoryStore = useCategoryStore()
const message = useMessage()
const saving = ref(false)
const showCategoryManager = ref(false)
const addingCategory = ref(false)

const now = new Date()
const selectedMonth = ref(new Date(now.getFullYear(), now.getMonth()).getTime())

interface IncomeItem {
  category: string
  name: string
  amount: number
}

const items = ref<IncomeItem[]>([])

const newCategory = ref({
  code: '',
  name: '',
})

const categoryOptions = computed(() =>
  categoryStore.incomeCategories.map(cat => ({
    label: cat.name,
    value: cat.code,
  }))
)

function getMonthStr(timestamp: number) {
  const d = new Date(timestamp)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}

const totalIncome = computed(() =>
  items.value.reduce((sum, item) => sum + (item.amount || 0), 0)
)

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function addItem() {
  items.value.push({ category: '', name: '', amount: 0 })
}

function removeItem(index: number) {
  items.value.splice(index, 1)
}

async function handleMonthChange() {
  await incomeStore.fetchByMonth(getMonthStr(selectedMonth.value))
  items.value = incomeStore.items.map(item => ({
    category: item.category,
    name: item.name,
    amount: item.amount,
  }))
}

async function handleSave() {
  saving.value = true
  try {
    const validItems = items.value.filter(item => item.name && item.amount > 0 && item.category)
    await incomeStore.save(getMonthStr(selectedMonth.value), validItems)
    message.success('保存成功')
  } catch (e: any) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function handleAddCategory() {
  if (!newCategory.value.code || !newCategory.value.name) {
    message.warning('请填写完整的分类信息')
    return
  }

  addingCategory.value = true
  try {
    await categoryStore.create({
      code: newCategory.value.code,
      name: newCategory.value.name,
      type: 'income',
    })
    newCategory.value = { code: '', name: '' }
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
.income-view {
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
:global(.dark) .category-item {
  border-bottom-color: #3a3a3a;
}
</style>
