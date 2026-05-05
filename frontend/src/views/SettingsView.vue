<template>
  <div class="settings-view">
    <n-card title="AI 服务设置">
      <n-form label-placement="left" label-width="120">
        <n-form-item label="AI 提供商">
          <n-select v-model:value="form.ai_provider" :options="providerOptions" />
        </n-form-item>

        <n-form-item label="API Key">
          <n-input
            v-model:value="form.ai_api_key"
            type="password"
            show-password-on="click"
            placeholder="输入 API Key"
          />
        </n-form-item>

        <n-form-item label="模型">
          <n-input v-model:value="form.ai_model" placeholder="如: deepseek-chat" />
        </n-form-item>

        <n-form-item label="API Base URL">
          <n-input v-model:value="form.ai_base_url" placeholder="可选，留空使用默认" />
        </n-form-item>

        <n-form-item>
          <n-button type="primary" @click="handleSave" :loading="saving">保存设置</n-button>
        </n-form-item>
      </n-form>

      <n-alert v-if="settings?.has_api_key" type="success" style="margin-top: 16px">
        API Key 已配置
      </n-alert>
    </n-card>

    <n-card title="外观设置" style="margin-top: 16px">
      <n-form-item label="主题" label-placement="left" label-width="120">
        <n-switch :value="themeStore.isDark" @update:value="themeStore.toggle()">
          <template #checked>暗色</template>
          <template #unchecked>亮色</template>
        </n-switch>
      </n-form-item>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import axios from 'axios'
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()
const message = useMessage()
const saving = ref(false)

const settings = ref<any>(null)

const form = ref({
  ai_provider: 'deepseek',
  ai_api_key: '',
  ai_model: 'deepseek-chat',
  ai_base_url: '',
})

const providerOptions = [
  { label: 'DeepSeek (推荐)', value: 'deepseek' },
  { label: 'Qwen (通义千问)', value: 'qwen' },
  { label: 'Claude', value: 'claude' },
  { label: 'OpenAI', value: 'openai' },
]

async function loadSettings() {
  try {
    const res = await axios.get('/api/settings/')
    settings.value = res.data
    form.value.ai_provider = res.data.ai_provider
    form.value.ai_model = res.data.ai_model
    form.value.ai_base_url = res.data.ai_base_url || ''
  } catch (e) {
    console.error('Failed to load settings', e)
  }
}

async function handleSave() {
  saving.value = true
  try {
    await axios.put('/api/settings/', form.value)
    message.success('设置已保存')
    await loadSettings()
  } catch (e: any) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadSettings()
})
</script>

<style scoped>
.settings-view {
  max-width: 600px;
  margin: 0 auto;
}
</style>
