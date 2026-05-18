<template>
  <n-layout has-sider style="height: 100vh">
    <n-layout-sider
      bordered
      :collapsed="collapsed"
      collapse-mode="width"
      :collapsed-width="64"
      :width="220"
      show-trigger
      @collapse="collapsed = true"
      @expand="collapsed = false"
      :native-scrollbar="false"
      class="sider"
    >
      <div class="logo">
        <div class="logo-icon">FV</div>
        <transition name="fade">
          <span v-if="!collapsed" class="logo-text">FinVault</span>
        </transition>
      </div>
      <n-menu
        :collapsed="collapsed"
        :collapsed-width="64"
        :collapsed-icon-size="22"
        :options="menuOptions"
        :value="activeKey"
        @update:value="handleMenuClick"
        class="menu"
        style="flex: 1"
      />
      <div v-if="authStore.user" class="user-info" :class="{ collapsed }">
        <template v-if="!collapsed">
          <span class="username">{{ authStore.user.username }}</span>
          <n-button text size="small" @click="handleLogout" class="logout-btn">退出</n-button>
        </template>
        <n-button v-else text size="small" @click="handleLogout" class="logout-btn">🚪</n-button>
      </div>
    </n-layout-sider>
    <n-layout>
      <n-layout-content class="content-area" :class="{ 'dark-mode': themeStore.isDark }">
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
import { useThemeStore } from '@/stores/theme'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const collapsed = ref(false)
const themeStore = useThemeStore()
const authStore = useAuthStore()

const activeKey = computed(() => route.name as string)

function renderIcon(icon: string) {
  return () => h('span', { style: 'font-size: 18px' }, icon)
}

const menuOptions: MenuOption[] = [
  { label: '仪表盘', key: 'dashboard', icon: renderIcon('📊') },
  { label: '资产管理', key: 'wealth', icon: renderIcon('💰') },
  { label: '支出配置', key: 'expense', icon: renderIcon('📉') },
  { label: 'AI 助手', key: 'ai', icon: renderIcon('🤖') },
  { label: '设置', key: 'settings', icon: renderIcon('⚙️') },
]

function handleMenuClick(key: string) {
  router.push({ name: key })
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.sider {
  background: linear-gradient(180deg, #1a1f36 0%, #252b42 100%);
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.logo-icon {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #18a058, #36ad6a);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  color: white;
  letter-spacing: -0.5px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  letter-spacing: 0.5px;
}

.fade-enter-active, .fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

:deep(.n-menu) {
  --n-text-color: rgba(255,255,255,0.85) !important;
  --n-text-color-hover: #18a058 !important;
  --n-text-color-active: #18a058 !important;
  --n-item-text-color: rgba(255,255,255,0.85) !important;
  --n-item-text-color-hover: #18a058 !important;
  --n-item-text-color-active: #18a058 !important;
  --n-item-icon-color: rgba(255,255,255,0.6) !important;
  --n-item-icon-color-hover: #18a058 !important;
  --n-item-icon-color-active: #18a058 !important;
  --n-item-color-active: rgba(24,160,88,0.15) !important;
  --n-item-color-hover: rgba(255,255,255,0.05) !important;
  --n-arrow-color: rgba(255,255,255,0.5) !important;
  background: transparent;
  padding: 8px;
}

:deep(.n-layout-sider-trigger) {
  background: rgba(0,0,0,0.2);
}

.user-info {
  padding: 12px 16px;
  border-top: 1px solid rgba(255,255,255,0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: rgba(255,255,255,0.7);
  font-size: 13px;
}

.user-info.collapsed {
  justify-content: center;
  padding: 12px 8px;
}

.username {
  font-weight: 500;
}

.logout-btn {
  color: rgba(255,255,255,0.5) !important;
}

.logout-btn:hover {
  color: #ff6b6b !important;
}

.content-area {
  padding: 24px;
  background: #f7f8fa;
  transition: background-color 0.3s;
}

.content-area.dark-mode {
  background: #1e1e1e;
}
</style>
