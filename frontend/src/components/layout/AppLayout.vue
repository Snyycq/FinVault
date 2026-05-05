<template>
  <n-layout has-sider style="height: 100vh">
    <n-layout-sider
      bordered
      :collapsed="collapsed"
      collapse-mode="width"
      :collapsed-width="64"
      :width="200"
      show-trigger
      @collapse="collapsed = true"
      @expand="collapsed = false"
    >
      <div class="logo">
        <span v-if="!collapsed">FinVault</span>
        <span v-else>FV</span>
      </div>
      <n-menu
        :collapsed="collapsed"
        :collapsed-width="64"
        :collapsed-icon-size="22"
        :options="menuOptions"
        :value="activeKey"
        @update:value="handleMenuClick"
      />
    </n-layout-sider>
    <n-layout>
      <n-layout-content style="padding: 24px">
        <router-view />
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup lang="ts">
import { ref, computed, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { NIcon } from 'naive-ui'
import type { MenuOption } from 'naive-ui'

const router = useRouter()
const route = useRoute()
const collapsed = ref(false)

const activeKey = computed(() => route.name as string)

function renderIcon(icon: string) {
  return () => h('span', { style: 'font-size: 18px' }, icon)
}

const menuOptions: MenuOption[] = [
  { label: '仪表盘', key: 'dashboard', icon: renderIcon('📊') },
  { label: '资产管理', key: 'wealth', icon: renderIcon('💰') },
  { label: '收入配置', key: 'income', icon: renderIcon('📈') },
  { label: '支出配置', key: 'expense', icon: renderIcon('📉') },
  { label: 'AI 助手', key: 'ai', icon: renderIcon('🤖') },
  { label: '设置', key: 'settings', icon: renderIcon('⚙️') },
]

function handleMenuClick(key: string) {
  router.push({ name: key })
}
</script>

<style scoped>
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
  color: #18a058;
}
</style>
