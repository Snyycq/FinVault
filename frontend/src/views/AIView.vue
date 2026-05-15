<template>
  <div class="ai-view">
    <n-card title="AI 财务助手">
      <div class="quick-actions">
        <n-button
          v-for="action in quickActions"
          :key="action.id"
          size="small"
          @click="sendMessage(action.prompt)"
        >
          {{ action.label }}
        </n-button>
      </div>

      <div class="chat-container" :class="{ 'dark-mode': themeStore.isDark }" ref="chatContainer">
        <div v-for="(msg, index) in messages" :key="index" :class="['message', msg.role]">
          <div class="message-content" :style="themeStore.isDark ? (msg.role === 'user' ? { background: '#18a058', borderColor: '#18a058', color: '#000' } : { background: '#4a4a4a', borderColor: '#4a4a4a', color: '#fff' }) : {}">{{ msg.content }}</div>
        </div>
        <div v-if="loading" class="message assistant">
          <div class="message-content typing" :style="themeStore.isDark ? { color: 'rgba(255,255,255,0.8)' } : {}">思考中...</div>
        </div>
      </div>

      <div class="input-area">
        <n-input
          v-model:value="inputText"
          type="textarea"
          placeholder="输入你的问题..."
          :autosize="{ minRows: 1, maxRows: 4 }"
          @keydown.enter.exact="handleSend"
        />
        <n-button type="primary" @click="handleSend" :loading="loading" :disabled="!inputText.trim()">
          发送
        </n-button>
      </div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import axios from 'axios'
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()

interface Message {
  role: 'user' | 'assistant'
  content: string
}

const messages = ref<Message[]>([])
const inputText = ref('')
const loading = ref(false)
const quickActions = ref<{ id: string; label: string; prompt: string }[]>([])
const chatContainer = ref<HTMLElement>()

async function loadQuickActions() {
  try {
    const res = await axios.get('/api/ai/quick-actions')
    quickActions.value = res.data
  } catch (e) {
    console.error('Failed to load quick actions', e)
  }
}

async function sendMessage(text: string) {
  if (!text.trim() || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true

  await nextTick()
  scrollToBottom()

  try {
    const res = await axios.post('/api/ai/chat', { message: text })
    messages.value.push({ role: 'assistant', content: res.data.reply })
  } catch (e: any) {
    messages.value.push({
      role: 'assistant',
      content: '请求失败: ' + (e.message || '未知错误'),
    })
  } finally {
    loading.value = false
    await nextTick()
    scrollToBottom()
  }
}

function handleSend(e: KeyboardEvent | Event) {
  if (e instanceof KeyboardEvent && e.shiftKey) return
  e.preventDefault()
  sendMessage(inputText.value)
}

function scrollToBottom() {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

onMounted(() => {
  loadQuickActions()
})
</script>

<style scoped>
.ai-view {
  max-width: 800px;
  margin: 0 auto;
}
.quick-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
}
.chat-container {
  height: 400px;
  overflow-y: auto;
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
  margin-bottom: 16px;
}
.message {
  margin-bottom: 12px;
  display: flex;
}
.message.user {
  justify-content: flex-end;
}
.message.assistant {
  justify-content: flex-start;
}
.message-content {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 12px;
  white-space: pre-wrap;
  word-break: break-word;
}
.message.user .message-content {
  background: #18a058;
  color: white;
  border-bottom-right-radius: 4px;
}
.message.assistant .message-content {
  background: white;
  border: 1px solid #e0e0e0;
  border-bottom-left-radius: 4px;
}
.message-content.typing {
  color: #999;
  font-style: italic;
}
.input-area {
  display: flex;
  gap: 8px;
}
.input-area textarea {
  flex: 1;
}

/* 暗色主题适配 */
.chat-container.dark-mode {
  background: #252525;
}

.message-content.dark-mode {
  background: #18a058;
  border-color: #18a058;
  color: white;
}

.message-content.typing.dark-mode {
  color: rgba(255,255,255,0.8);
}
</style>
