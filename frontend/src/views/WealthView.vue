<template>
  <div class="wealth-view">
    <div class="header">
      <h2>资产管理</h2>
      <n-button type="primary" @click="openCreateForm">新建快照</n-button>
    </div>

    <n-spin :show="wealthStore.loading">
      <n-empty v-if="wealthStore.snapshots.length === 0" description="暂无数据，点击右上角创建第一个财富快照" />

      <n-card v-for="snapshot in wealthStore.snapshots" :key="snapshot.id" style="margin-bottom: 16px">
        <template #header>
          <span>{{ snapshot.snapshot_date }}</span>
          <span style="margin-left: 12px; color: #18a058; font-weight: bold">
            ¥{{ formatNumber(snapshot.total_wealth) }}
          </span>
        </template>
        <template #header-extra>
          <n-button size="small" type="primary" text @click="openEditForm(snapshot)" style="margin-right: 8px">
            编辑
          </n-button>
          <n-popconfirm @positive-click="handleDelete(snapshot.id)">
            <template #trigger>
              <n-button size="small" type="error" text>删除</n-button>
            </template>
            确定删除这个快照？
          </n-popconfirm>
        </template>
        <n-data-table
          :columns="assetColumns"
          :data="snapshot.asset_items"
          :bordered="false"
          size="small"
        />
      </n-card>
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
            <div v-for="(item, index) in formData.asset_items" :key="index" class="asset-row">
              <n-select
                v-model:value="item.category"
                :options="assetCategoryOptions"
                placeholder="分类"
                style="width: 120px"
              />
              <n-input v-model:value="item.name" placeholder="名称" style="flex: 1; margin: 0 8px" />
              <n-input-number
                v-model:value="item.amount"
                placeholder="金额"
                :step="1000"
                style="width: 150px"
              />
              <n-button size="small" type="error" text @click="removeAsset(index)">删除</n-button>
            </div>
            <n-button size="small" dashed @click="addAsset" style="margin-top: 8px">+ 添加资产</n-button>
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
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { useWealthStore } from '@/stores/wealth'
import { ASSET_CATEGORIES } from '@/utils/constants'

const wealthStore = useWealthStore()
const message = useMessage()
const showForm = ref(false)
const submitting = ref(false)
const isEditing = ref(false)
const editingId = ref<number | null>(null)

const assetCategoryOptions = Object.entries(ASSET_CATEGORIES).map(([value, label]) => ({
  label,
  value,
}))

const formData = ref({
  snapshot_date: Date.now(),
  notes: '',
  asset_items: [{ category: 'deposit', name: '', amount: 0 }],
})

const rules = {
  snapshot_date: { required: true, message: '请选择日期', trigger: 'change' },
}

const assetColumns = [
  { title: '分类', key: 'category', render: (row: any) => ASSET_CATEGORIES[row.category] || row.category },
  { title: '名称', key: 'name' },
  {
    title: '金额',
    key: 'amount',
    render: (row: any) => `¥${row.amount.toLocaleString()}`,
  },
]

const totalAmount = computed(() =>
  formData.value.asset_items.reduce((sum, item) => sum + (item.amount || 0), 0)
)

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function addAsset() {
  formData.value.asset_items.push({ category: 'deposit', name: '', amount: 0 })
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
    asset_items: [{ category: 'deposit', name: '', amount: 0 }],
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
.asset-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  gap: 8px;
}
</style>
