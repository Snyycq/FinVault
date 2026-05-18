<template>
  <div class="wealth-view">
    <div class="header">
      <h2>资产管理</h2>
      <n-button type="primary" @click="showForm = true">新建快照</n-button>
    </div>

    <n-spin :show="wealthStore.loading">
      <n-card v-if="wealthStore.snapshots.length > 0">
        <n-tabs v-model:value="activeSnapshot" type="line" animated>
          <n-tab-pane
            v-for="snapshot in wealthStore.snapshots"
            :key="snapshot.id"
            :name="snapshot.id"
            :tab="snapshot.snapshot_date"
          >
            <div class="snapshot-header">
              <span class="total-wealth">总资产: ¥{{ formatNumber(snapshot.total_wealth) }}</span>
              <div class="snapshot-actions">
                <n-button size="small" type="primary" text @click="openEditForm(snapshot)">编辑</n-button>
                <n-popconfirm @positive-click="handleDelete(snapshot.id)">
                  <template #trigger>
                    <n-button size="small" type="error" text>删除</n-button>
                  </template>
                  确定删除这个快照？
                </n-popconfirm>
              </div>
            </div>

            <div v-for="(item, index) in snapshot.asset_items" :key="index" class="item-row">
              <n-select
                :value="item.category"
                :options="assetCategoryOptions"
                placeholder="选择分类"
                style="flex: 1"
                disabled
              />
              <n-input-number
                :value="item.amount"
                placeholder="金额"
                :step="1000"
                style="flex: 1"
                disabled
              />
            </div>

            <div class="tab-total">资产合计: ¥{{ formatNumber(snapshot.total_wealth) }}</div>
          </n-tab-pane>
        </n-tabs>
      </n-card>

      <n-empty v-else description="暂无数据，点击右上角创建第一个财富快照" />
    </n-spin>

    <n-modal v-model:show="showForm" :title="isEditing ? '编辑财富快照' : '新建财富快照'" preset="card" style="max-width: 600px">
      <n-form ref="formRef" :model="formData" :rules="rules">
        <n-form-item label="日期" path="snapshot_date">
          <n-date-picker v-model:value="formData.snapshot_date" type="date" style="width: 100%" :disabled="isEditing" />
        </n-form-item>

        <n-form-item label="备注">
          <n-input v-model:value="formData.notes" type="textarea" placeholder="可选" />
        </n-form-item>

        <n-form-item label="资产明细">
          <div style="width: 100%">
            <div v-for="(item, index) in formData.asset_items" :key="index" class="item-row">
              <n-select
                v-model:value="item.category"
                :options="assetCategoryOptions"
                placeholder="选择分类"
                style="flex: 1"
                @update:value="(val: string) => handleCategoryChange(index, val)"
              />
              <n-input-number
                v-model:value="item.amount"
                placeholder="金额"
                :step="1000"
                style="flex: 1"
              />
              <n-button size="small" type="error" text @click="removeAsset(index)">删除</n-button>
            </div>
            <div style="display: flex; gap: 8px; margin-top: 12px">
              <n-button dashed @click="addAsset">+ 添加资产</n-button>
              <n-button dashed @click="showCategoryManager = true">管理分类</n-button>
            </div>
          </div>
        </n-form-item>

        <div style="text-align: right; margin-top: 16px">
          <span style="margin-right: 16px; color: #666">
            合计: ¥{{ formatNumber(totalAmount) }}
          </span>
          <n-button @click="showForm = false" style="margin-right: 8px">取消</n-button>
          <n-button type="primary" @click="handleSubmit" :loading="submitting">保存</n-button>
        </div>
      </n-form>
    </n-modal>

    <!-- 分类管理弹窗 -->
    <n-modal v-model:show="showCategoryManager" title="管理资产分类" preset="card" style="max-width: 500px">
      <div v-for="(label, code) in localCategories" :key="code" class="category-item">
        <span>{{ label }}</span>
        <n-button size="small" type="error" text @click="handleDeleteCategory(code as string)">删除</n-button>
      </div>

      <n-divider />

      <div class="add-category-form">
        <n-input v-model:value="newCategoryName" placeholder="输入分类名称（如: 债券）" style="flex: 1; margin-right: 8px" />
        <n-button type="primary" @click="handleAddCategory">添加</n-button>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useMessage } from 'naive-ui'
import { useWealthStore } from '@/stores/wealth'
import { ASSET_CATEGORIES } from '@/utils/constants'

const wealthStore = useWealthStore()
const message = useMessage()
const showForm = ref(false)
const showCategoryManager = ref(false)
const submitting = ref(false)
const isEditing = ref(false)
const editingId = ref<number | null>(null)
const activeSnapshot = ref<number | null>(null)

// 本地分类管理
const STORAGE_KEY = 'finvault_asset_categories'
const localCategories = ref<Record<string, string>>(loadCategories())

function loadCategories(): Record<string, string> {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (saved) {
    return JSON.parse(saved)
  }
  return { ...ASSET_CATEGORIES }
}

function saveCategories() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(localCategories.value))
}

const newCategoryName = ref('')

const assetCategoryOptions = computed(() =>
  Object.entries(localCategories.value).map(([value, label]) => ({ label, value }))
)

const formData = ref({
  snapshot_date: Date.now(),
  notes: '',
  asset_items: [{ category: 'deposit', name: '存款', amount: 0 }],
})

const rules = {
  snapshot_date: { required: true, message: '请选择日期', trigger: 'change' },
}

const totalAmount = computed(() =>
  formData.value.asset_items.reduce((sum, item) => sum + (item.amount || 0), 0)
)

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function handleCategoryChange(index: number, category: string) {
  formData.value.asset_items[index].name = localCategories.value[category] || category
}

function addAsset() {
  formData.value.asset_items.push({ category: 'deposit', name: '存款', amount: 0 })
}

function removeAsset(index: number) {
  formData.value.asset_items.splice(index, 1)
}

function openCreateForm() {
  isEditing.value = false
  editingId.value = null
  formData.value = {
    snapshot_date: Date.now(),
    notes: '',
    asset_items: [{ category: 'deposit', name: '存款', amount: 0 }],
  }
  showForm.value = true
}

function openEditForm(snapshot: any) {
  isEditing.value = true
  editingId.value = snapshot.id
  const date = new Date(snapshot.snapshot_date)
  formData.value = {
    snapshot_date: date.getTime(),
    notes: snapshot.notes || '',
    asset_items: snapshot.asset_items.map((item: any) => ({
      category: item.category,
      name: item.name,
      amount: item.amount,
    })),
  }
  showForm.value = true
}

function generateCategoryCode(name: string): string {
  const timestamp = Date.now().toString(36)
  const random = Math.random().toString(36).substring(2, 6)
  return `${name.substring(0, 10)}_${timestamp}${random}`
}

function handleAddCategory() {
  if (!newCategoryName.value.trim()) {
    message.warning('请输入分类名称')
    return
  }
  const code = generateCategoryCode(newCategoryName.value.trim())
  localCategories.value[code] = newCategoryName.value.trim()
  saveCategories()
  newCategoryName.value = ''
  message.success('添加成功')
}

function handleDeleteCategory(code: string) {
  delete localCategories.value[code]
  saveCategories()
  message.success('删除成功')
}

async function handleSubmit() {
  if (formData.value.asset_items.length === 0) {
    message.warning('请至少添加一项资产')
    return
  }

  submitting.value = true
  try {
    const date = new Date(formData.value.snapshot_date)
    const dateStr = date.toISOString().split('T')[0]

    if (isEditing.value && editingId.value) {
      await wealthStore.update(editingId.value, {
        notes: formData.value.notes || undefined,
        asset_items: formData.value.asset_items,
      })
      message.success('更新成功')
    } else {
      await wealthStore.create({
        snapshot_date: dateStr,
        notes: formData.value.notes || undefined,
        asset_items: formData.value.asset_items,
      })
      message.success('创建成功')
    }

    showForm.value = false
  } catch (e: any) {
    message.error('操作失败: ' + (e.message || '未知错误'))
  } finally {
    submitting.value = false
  }
}

async function handleDelete(id: number) {
  try {
    await wealthStore.remove(id)
    message.success('删除成功')
  } catch (e: any) {
    message.error('删除失败')
  }
}

onMounted(() => {
  wealthStore.fetch()
})

watch(() => wealthStore.snapshots, (newSnapshots) => {
  if (newSnapshots.length > 0 && !activeSnapshot.value) {
    activeSnapshot.value = newSnapshots[0].id
  }
}, { immediate: true })
</script>

<style scoped>
.wealth-view {
  max-width: 900px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.snapshot-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.total-wealth {
  font-size: 16px;
  font-weight: 600;
  color: #18a058;
}

.snapshot-actions {
  display: flex;
  gap: 8px;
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
  font-weight: 600;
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
</style>
