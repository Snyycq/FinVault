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
      </div>
    </n-spin>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useDashboardStore } from '@/stores/dashboard'
import { useThemeStore } from '@/stores/theme'

const dashboardStore = useDashboardStore()
const themeStore = useThemeStore()

const chartRef = ref<HTMLElement>()
let chart: echarts.ECharts | null = null

const activeTab = ref<'wealth' | 'expense'>('wealth')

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

onMounted(async () => {
  await dashboardStore.fetch()
  await nextTick()
  initChart()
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
</style>
