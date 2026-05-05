<template>
  <div class="dashboard">
    <n-spin :show="dashboardStore.loading">
      <n-grid :cols="4" :x-gap="16" :y-gap="16">
        <n-gi>
          <n-card title="总资产" size="small">
            <div class="stat-value">¥{{ formatNumber(dashboardStore.data?.summary.total_wealth || 0) }}</div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="月收入" size="small">
            <div class="stat-value income">¥{{ formatNumber(dashboardStore.data?.summary.monthly_income || 0) }}</div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="月支出" size="small">
            <div class="stat-value expense">¥{{ formatNumber(dashboardStore.data?.summary.monthly_expense || 0) }}</div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="储蓄率" size="small">
            <div class="stat-value">{{ dashboardStore.data?.summary.savings_rate || 0 }}%</div>
          </n-card>
        </n-gi>
      </n-grid>

      <n-grid :cols="2" :x-gap="16" :y-gap="16" style="margin-top: 16px">
        <n-gi>
          <n-card title="资产构成">
            <div ref="assetChartRef" style="height: 300px"></div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="财富趋势">
            <div ref="trendChartRef" style="height: 300px"></div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="收入来源">
            <div ref="incomeChartRef" style="height: 300px"></div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card title="支出渠道">
            <div ref="expenseChartRef" style="height: 300px"></div>
          </n-card>
        </n-gi>
      </n-grid>
    </n-spin>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useDashboardStore } from '@/stores/dashboard'

const dashboardStore = useDashboardStore()

const assetChartRef = ref<HTMLElement>()
const trendChartRef = ref<HTMLElement>()
const incomeChartRef = ref<HTMLElement>()
const expenseChartRef = ref<HTMLElement>()

let assetChart: echarts.ECharts | null = null
let trendChart: echarts.ECharts | null = null
let incomeChart: echarts.ECharts | null = null
let expenseChart: echarts.ECharts | null = null

function formatNumber(num: number) {
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function initCharts() {
  if (assetChartRef.value) assetChart = echarts.init(assetChartRef.value)
  if (trendChartRef.value) trendChart = echarts.init(trendChartRef.value)
  if (incomeChartRef.value) incomeChart = echarts.init(incomeChartRef.value)
  if (expenseChartRef.value) expenseChart = echarts.init(expenseChartRef.value)
}

function updateCharts() {
  const data = dashboardStore.data
  if (!data) return

  // Asset pie chart
  assetChart?.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: data.asset_composition.map(item => ({
        name: item.label,
        value: item.total,
      })),
      label: { formatter: '{b}\n{d}%' },
    }],
  })

  // Wealth trend
  trendChart?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: data.wealth_trend.map(p => p.date),
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: (v: number) => `¥${(v / 10000).toFixed(0)}万`,
      },
    },
    series: [{
      type: 'line',
      data: data.wealth_trend.map(p => p.total_wealth),
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(24, 160, 88, 0.3)' },
          { offset: 1, color: 'rgba(24, 160, 88, 0.05)' },
        ]),
      },
      lineStyle: { color: '#18a058' },
      itemStyle: { color: '#18a058' },
    }],
  })

  // Income pie chart
  incomeChart?.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: data.income_composition.map(item => ({
        name: item.label,
        value: item.total,
      })),
      label: { formatter: '{b}\n{d}%' },
      itemStyle: { color: '#18a058' },
    }],
  })

  // Expense pie chart
  expenseChart?.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: data.expense_composition.map(item => ({
        name: item.label,
        value: item.total,
      })),
      label: { formatter: '{b}\n{d}%' },
      itemStyle: { color: '#d03050' },
    }],
  })
}

onMounted(async () => {
  await dashboardStore.fetch()
  await nextTick()
  initCharts()
  updateCharts()
})

watch(() => dashboardStore.data, () => {
  updateCharts()
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}
.stat-value {
  font-size: 24px;
  font-weight: bold;
}
.stat-value.income {
  color: #18a058;
}
.stat-value.expense {
  color: #d03050;
}
</style>
