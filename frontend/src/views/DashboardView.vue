<template>
  <div class="dashboard">
    <n-spin :show="dashboardStore.loading">
      <!-- 切换按钮 -->
      <div class="switch-bar" :class="{ 'dark-mode': themeStore.isDark }">
        <div
          class="switch-btn"
          :class="{ active: activeTab === 'wealth', 'dark-mode': themeStore.isDark }"
          @click="switchTab('wealth')"
        >
          总资产
        </div>
        <div
          class="switch-btn"
          :class="{ active: activeTab === 'expense', 'dark-mode': themeStore.isDark }"
          @click="switchTab('expense')"
        >
          总支出
        </div>
      </div>

      <!-- 饼图 -->
      <div class="chart-container" :class="{ 'dark-mode': themeStore.isDark }">
        <div ref="chartRef" style="height: 400px"></div>

        <!-- 编辑按钮 -->
        <div class="edit-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="showEditor = true">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
            <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
          </svg>
        </div>
      </div>
    </n-spin>

    <!-- 编辑弹窗 -->
    <n-modal v-model:show="showEditor" :mask-closable="true" transform-origin="center">
      <div class="editor-modal" :class="{ 'dark-mode': themeStore.isDark }">
        <div class="editor-header" :class="{ 'dark-mode': themeStore.isDark }">
          <h3>{{ activeTab === 'wealth' ? '编辑资产' : '编辑支出' }}</h3>
          <div class="close-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="showEditor = false">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </div>
        </div>

        <div class="editor-body">
          <!-- 资产编辑 -->
          <template v-if="activeTab === 'wealth'">
            <div v-for="(item, index) in wealthItems" :key="index" class="editor-row">
              <n-select
                v-model:value="item.category"
                :options="assetCategoryOptions"
                placeholder="分类"
                style="width: 120px"
              />
              <n-input v-model:value="item.name" placeholder="名称" style="flex: 1; margin: 0 12px" />
              <n-input-number v-model:value="item.amount" :step="1000" style="width: 140px" />
              <div class="delete-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="removeWealthItem(index)">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </div>
            </div>
            <div class="add-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="addWealthItem">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="12" y1="5" x2="12" y2="19"></line>
                <line x1="5" y1="12" x2="19" y2="12"></line>
              </svg>
              添加资产
            </div>
          </template>

          <!-- 支出编辑 -->
          <template v-else>
            <div class="expense-tabs" :class="{ 'dark-mode': themeStore.isDark }">
              <div
                class="expense-tab"
                :class="{ active: expenseTab === 'necessary', 'dark-mode': themeStore.isDark }"
                @click="expenseTab = 'necessary'"
              >
                必要支出
              </div>
              <div
                class="expense-tab"
                :class="{ active: expenseTab === 'wants', 'dark-mode': themeStore.isDark }"
                @click="expenseTab = 'wants'"
              >
                想要支出
              </div>
            </div>

            <div v-for="(item, index) in currentExpenseItems" :key="index" class="editor-row">
              <n-select
                v-model:value="item.category"
                :options="expenseCategoryOptions"
                placeholder="分类"
                style="width: 120px"
              />
              <n-input v-model:value="item.name" placeholder="名称" style="flex: 1; margin: 0 12px" />
              <n-input-number v-model:value="item.amount" :step="100" style="width: 140px" />
              <div class="delete-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="removeExpenseItem(index)">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </div>
            </div>
            <div class="add-btn" :class="{ 'dark-mode': themeStore.isDark }" @click="addExpenseItem">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="12" y1="5" x2="12" y2="19"></line>
                <line x1="5" y1="12" x2="19" y2="12"></line>
              </svg>
              添加{{ expenseTab === 'necessary' ? '必要' : '想要' }}支出
            </div>
          </template>
        </div>

        <div class="editor-footer" :class="{ 'dark-mode': themeStore.isDark }">
          <div class="total" :class="{ 'dark-mode': themeStore.isDark }">合计: ¥{{ formatNumber(currentTotal) }}</div>
          <div class="footer-actions">
            <n-button @click="showEditor = false">取消</n-button>
            <n-button type="primary" @click="handleSave" :loading="saving">保存</n-button>
          </div>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useMessage } from 'naive-ui'
import { useDashboardStore } from '@/stores/dashboard'
import { useThemeStore } from '@/stores/theme'
import { ASSET_CATEGORIES } from '@/utils/constants'
import axios from 'axios'

const dashboardStore = useDashboardStore()
const themeStore = useThemeStore()
const message = useMessage()

const chartRef = ref<HTMLElement>()
let chart: echarts.ECharts | null = null

const activeTab = ref<'wealth' | 'expense'>('wealth')
const showEditor = ref(false)
const saving = ref(false)
const expenseTab = ref<'necessary' | 'wants'>('necessary')

// 资产数据
interface WealthItem {
  category: string
  name: string
  amount: number
}
const wealthItems = ref<WealthItem[]>([{ category: 'deposit', name: '', amount: 0 }])

// 支出数据
interface ExpenseItem {
  category: string
  expense_type: 'necessary' | 'wants'
  name: string
  amount: number
}
const necessaryItems = ref<ExpenseItem[]>([{ category: '', expense_type: 'necessary', name: '', amount: 0 }])
const wantsItems = ref<ExpenseItem[]>([{ category: '', expense_type: 'wants', name: '', amount: 0 }])

// 分类选项
const assetCategoryOptions = computed(() =>
  Object.entries(ASSET_CATEGORIES).map(([value, label]) => ({ label, value }))
)

const expenseCategoryOptions = ref<{ label: string; value: string }[]>([])

const currentExpenseItems = computed(() =>
  expenseTab.value === 'necessary' ? necessaryItems.value : wantsItems.value
)

const currentTotal = computed(() => {
  if (activeTab.value === 'wealth') {
    return wealthItems.value.reduce((sum, item) => sum + (item.amount || 0), 0)
  } else {
    return [...necessaryItems.value, ...wantsItems.value].reduce((sum, item) => sum + (item.amount || 0), 0)
  }
})

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function switchTab(tab: 'wealth' | 'expense') {
  activeTab.value = tab
  updateChart()
}

function initChart() {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value)
  }
}

function updateChart() {
  if (!chart || !dashboardStore.data) return

  const data = dashboardStore.data
  const isDark = themeStore.isDark
  const textColor = isDark ? '#e0e0e0' : '#333'
  const secondaryTextColor = isDark ? '#a0a0a0' : '#999'
  const borderColor = isDark ? '#2a2a2a' : '#fff'

  if (activeTab.value === 'wealth') {
    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
      color: ['#667eea', '#764ba2', '#11998e', '#38ef7d', '#f093fb', '#f5576c', '#4facfe', '#00f2fe'],
      series: [{
        type: 'pie',
        radius: ['45%', '70%'],
        data: data.asset_composition.map(item => ({
          name: item.label,
          value: item.total,
        })),
        label: { formatter: '{b}\n¥{c}', fontSize: 13, color: textColor },
        emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.3)' } },
        itemStyle: { borderRadius: 6, borderColor: borderColor, borderWidth: 2 },
      }],
      graphic: [{
        type: 'text', left: 'center', top: '45%',
        style: { text: '总资产', textAlign: 'center', fill: secondaryTextColor, fontSize: 14 }
      }, {
        type: 'text', left: 'center', top: '52%',
        style: { text: `¥${formatNumber(data.summary.total_wealth)}`, textAlign: 'center', fill: textColor, fontSize: 22, fontWeight: 'bold' }
      }],
    }, true)
  } else {
    const necessary = data.summary.monthly_necessary_expense || 0
    const wants = data.summary.monthly_wants_expense || 0

    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
      color: ['#eb3349', '#f45c43'],
      series: [{
        type: 'pie',
        radius: ['45%', '70%'],
        data: [
          { name: '必要支出', value: necessary },
          { name: '想要支出', value: wants },
        ].filter(item => item.value > 0),
        label: { formatter: '{b}\n¥{c}', fontSize: 13, color: textColor },
        emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.3)' } },
        itemStyle: { borderRadius: 6, borderColor: borderColor, borderWidth: 2 },
      }],
      graphic: [{
        type: 'text', left: 'center', top: '45%',
        style: { text: '总支出', textAlign: 'center', fill: secondaryTextColor, fontSize: 14 }
      }, {
        type: 'text', left: 'center', top: '52%',
        style: { text: `¥${formatNumber(data.summary.monthly_expense)}`, textAlign: 'center', fill: textColor, fontSize: 22, fontWeight: 'bold' }
      }],
    }, true)
  }
}

// 编辑器相关
function addWealthItem() {
  wealthItems.value.push({ category: 'deposit', name: '', amount: 0 })
}

function removeWealthItem(index: number) {
  wealthItems.value.splice(index, 1)
}

function addExpenseItem() {
  const type = expenseTab.value as 'necessary' | 'wants'
  if (type === 'necessary') {
    necessaryItems.value.push({ category: '', expense_type: 'necessary', name: '', amount: 0 })
  } else {
    wantsItems.value.push({ category: '', expense_type: 'wants', name: '', amount: 0 })
  }
}

function removeExpenseItem(index: number) {
  if (expenseTab.value === 'necessary') {
    necessaryItems.value.splice(index, 1)
  } else {
    wantsItems.value.splice(index, 1)
  }
}

async function loadEditorData() {
  try {
    // 加载资产数据
    const wealthRes = await axios.get('/api/wealth/')
    if (wealthRes.data.length > 0) {
      const latest = wealthRes.data[0]
      wealthItems.value = latest.asset_items.map((item: any) => ({
        category: item.category,
        name: item.name,
        amount: item.amount,
      }))
    } else {
      wealthItems.value = [{ category: 'deposit', name: '', amount: 0 }]
    }

    // 加载支出分类
    const catRes = await axios.get('/api/categories/?type=expense')
    expenseCategoryOptions.value = catRes.data.map((cat: any) => ({ label: cat.name, value: cat.code }))

    // 加载当前月支出
    const now = new Date()
    const currentMonth = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
    const expenseRes = await axios.get(`/api/expense/${currentMonth}`)
    necessaryItems.value = expenseRes.data
      .filter((i: any) => i.expense_type === 'necessary')
      .map((i: any) => ({ category: i.category, expense_type: 'necessary' as const, name: i.name, amount: i.amount }))
    wantsItems.value = expenseRes.data
      .filter((i: any) => i.expense_type === 'wants')
      .map((i: any) => ({ category: i.category, expense_type: 'wants' as const, name: i.name, amount: i.amount }))

    if (necessaryItems.value.length === 0) {
      necessaryItems.value = [{ category: '', expense_type: 'necessary', name: '', amount: 0 }]
    }
    if (wantsItems.value.length === 0) {
      wantsItems.value = [{ category: '', expense_type: 'wants', name: '', amount: 0 }]
    }
  } catch (e) {
    console.error('加载编辑数据失败:', e)
  }
}

async function handleSave() {
  saving.value = true
  try {
    if (activeTab.value === 'wealth') {
      const validItems = wealthItems.value.filter(i => i.name && i.amount > 0)
      if (validItems.length === 0) {
        message.warning('请至少添加一项资产')
        return
      }
      const now = new Date()
      const dateStr = now.toISOString().split('T')[0]
      await axios.post('/api/wealth/', {
        snapshot_date: dateStr,
        asset_items: validItems,
      })
    } else {
      const allItems = [
        ...necessaryItems.value.filter(i => i.name && i.amount > 0 && i.category),
        ...wantsItems.value.filter(i => i.name && i.amount > 0 && i.category),
      ]
      const now = new Date()
      const currentMonth = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
      await axios.put(`/api/expense/${currentMonth}`, allItems)
    }

    await dashboardStore.fetch()
    updateChart()
    showEditor.value = false
    message.success('保存成功')
  } catch (e: any) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

watch(showEditor, (val) => {
  if (val) loadEditorData()
})

onMounted(async () => {
  console.log('DashboardView mounted')
  await dashboardStore.fetch()
  console.log('Dashboard data loaded:', dashboardStore.data)
  await nextTick()
  console.log('chartRef:', chartRef.value)
  initChart()
  console.log('chart initialized:', chart)
  updateChart()
})

watch(() => dashboardStore.data, () => {
  updateChart()
})
</script>

<style scoped>
.dashboard {
  max-width: 800px;
  margin: 0 auto;
  padding-top: 40px;
}

.switch-bar {
  display: flex;
  justify-content: center;
  gap: 0;
  margin-bottom: 24px;
  background: #f0f0f0;
  border-radius: 12px;
  padding: 4px;
  width: fit-content;
  margin-left: auto;
  margin-right: auto;
}

.switch-btn {
  padding: 12px 32px;
  border-radius: 10px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 500;
  color: #666;
  transition: all 0.3s;
}

.switch-btn:hover {
  color: #333;
}

.switch-btn.active {
  background: #fff;
  color: #333;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.chart-container {
  position: relative;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  padding: 20px;
}

.edit-btn {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #999;
  transition: all 0.2s;
}

.edit-btn:hover {
  background: #eee;
  color: #666;
  transform: scale(1.05);
}

/* 弹窗样式 - iOS 风格 */
.editor-modal {
  width: 560px;
  max-height: 80vh;
  background: #fff;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0,0,0,0.15);
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f0f0f0;
}

.editor-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.close-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #999;
  transition: all 0.2s;
}

.close-btn:hover {
  background: #eee;
  color: #666;
}

.editor-body {
  padding: 20px 24px;
  max-height: 50vh;
  overflow-y: auto;
}

.editor-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.delete-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #ccc;
  transition: all 0.2s;
}

.delete-btn:hover {
  background: #fff0f0;
  color: #eb3349;
}

.add-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 12px;
  border: 1px dashed #ddd;
  border-radius: 10px;
  color: #999;
  cursor: pointer;
  transition: all 0.2s;
}

.add-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.expense-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  background: #f5f5f5;
  border-radius: 10px;
  padding: 4px;
}

.expense-tab {
  flex: 1;
  padding: 10px;
  text-align: center;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #666;
  transition: all 0.2s;
}

.expense-tab.active {
  background: #fff;
  color: #333;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-top: 1px solid #f0f0f0;
  background: #fafafa;
}

.total {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.footer-actions {
  display: flex;
  gap: 12px;
}

/* 暗色主题适配 */
.switch-bar.dark-mode {
  background: #2a2a2a;
}

.switch-btn.dark-mode {
  color: #a0a0a0;
}

.switch-btn.dark-mode:hover {
  color: #e0e0e0;
}

.switch-btn.active.dark-mode {
  background: #3a3a3a;
  color: #e0e0e0;
}

.chart-container.dark-mode {
  background: #2a2a2a;
}

.edit-btn.dark-mode {
  background: #3a3a3a;
  color: #a0a0a0;
}

.edit-btn.dark-mode:hover {
  background: #4a4a4a;
  color: #e0e0e0;
}

.editor-modal.dark-mode {
  background: #2a2a2a;
}

.editor-header.dark-mode {
  border-bottom-color: #3a3a3a;
}

.editor-header.dark-mode h3 {
  color: #e0e0e0;
}

.close-btn.dark-mode {
  background: #3a3a3a;
  color: #a0a0a0;
}

.close-btn.dark-mode:hover {
  background: #4a4a4a;
  color: #e0e0e0;
}

.delete-btn.dark-mode {
  color: #666;
}

.delete-btn.dark-mode:hover {
  background: rgba(235, 51, 73, 0.15);
  color: #eb3349;
}

.add-btn.dark-mode {
  border-color: #4a4a4a;
  color: #a0a0a0;
}

.add-btn.dark-mode:hover {
  border-color: #667eea;
  color: #667eea;
}

.expense-tabs.dark-mode {
  background: #2a2a2a;
}

.expense-tab.dark-mode {
  color: #a0a0a0;
}

.expense-tab.active.dark-mode {
  background: #3a3a3a;
  color: #e0e0e0;
}

.editor-footer.dark-mode {
  border-top-color: #3a3a3a;
  background: #252525;
}

.total.dark-mode {
  color: #e0e0e0;
}
</style>
