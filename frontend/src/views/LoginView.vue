<template>
  <div class="login-container">
    <!-- 金色装饰点 -->
    <div class="gold-dot"></div>
    <div class="gold-dot"></div>
    <div class="gold-dot"></div>
    <div class="gold-dot"></div>
    <div class="gold-dot"></div>

    <n-card class="login-card" :title="isRegister ? '注册账户' : '登录'">
      <n-form @submit.prevent="handleSubmit">
        <n-form-item label="用户名">
          <n-input v-model:value="form.username" placeholder="输入用户名" />
        </n-form-item>

        <n-form-item label="密码">
          <n-input v-model:value="form.password" type="password" show-password-on="click" placeholder="输入密码" />
        </n-form-item>

        <n-button type="primary" block :loading="loading" @click="handleSubmit" style="margin-top: 8px">
          {{ isRegister ? '注册' : '登录' }}
        </n-button>
      </n-form>

      <div style="text-align: center; margin-top: 16px">
        <n-button text @click="toggleMode" class="switch-btn">
          {{ isRegister ? '已有账户？去登录' : '没有账户？去注册' }}
        </n-button>
      </div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const message = useMessage()
const authStore = useAuthStore()

const isRegister = ref(false)
const loading = ref(false)
const form = ref({
  username: '',
  password: '',
})

function toggleMode() {
  isRegister.value = !isRegister.value
  form.value.username = ''
  form.value.password = ''
}

async function handleSubmit(e?: Event) {
  if (e) e.preventDefault()

  if (!form.value.username || !form.value.password) {
    message.warning('请输入用户名和密码')
    return
  }

  if (isRegister.value) {
    if (!/^[a-zA-Z0-9]+$/.test(form.value.username)) {
      message.warning('用户名只能包含英文和数字')
      return
    }
    if (!/^[a-zA-Z0-9]+$/.test(form.value.password)) {
      message.warning('密码只能包含英文和数字')
      return
    }
  }

  loading.value = true
  try {
    if (isRegister.value) {
      await authStore.register(form.value.username, form.value.password)
      message.success('注册成功')
    } else {
      await authStore.login(form.value.username, form.value.password)
      message.success('登录成功')
    }
    router.push('/')
  } catch (e: any) {
    message.error(e.response?.data?.detail || '操作失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0c2340 0%, #1a3a5c 50%, #2c5282 100%);
  position: relative;
  overflow: hidden;
}

.login-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background:
    radial-gradient(circle at 20% 80%, rgba(212, 175, 55, 0.15) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(212, 175, 55, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 50% 50%, rgba(255, 215, 0, 0.05) 0%, transparent 70%);
  pointer-events: none;
}

.login-container::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 200px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 320'%3E%3Cpath fill='%23d4af37' fill-opacity='0.1' d='M0,160L48,170.7C96,181,192,203,288,197.3C384,192,480,160,576,149.3C672,139,768,149,864,170.7C960,192,1056,224,1152,218.7C1248,213,1344,171,1392,149.3L1440,128L1440,320L1392,320C1344,320,1248,320,1152,320C1056,320,960,320,864,320C768,320,672,320,576,320C480,320,384,320,288,320C192,320,96,320,48,320L0,320Z'%3E%3C/path%3E%3C/svg%3E") no-repeat bottom;
  background-size: cover;
  pointer-events: none;
  animation: wave 8s ease-in-out infinite;
}

@keyframes wave {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.login-card {
  width: 400px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  box-shadow:
    0 25px 50px -12px rgba(0, 0, 0, 0.4),
    0 0 0 1px rgba(212, 175, 55, 0.2),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
  position: relative;
  z-index: 1;
}

.login-card :deep(.n-card-header) {
  text-align: center;
  padding: 24px 24px 0;
}

.login-card :deep(.n-card-header__main) {
  font-size: 24px;
  font-weight: 600;
  color: #1a3a5c;
}

.login-card :deep(.n-card__content) {
  padding: 24px;
}

/* 表单标签颜色 */
.login-card :deep(.n-form-item-label__text) {
  color: #1a1a1a !important;
  font-weight: 500;
}

/* 输入框样式 */
.login-card :deep(.n-input) {
  --n-text-color: #1a1a1a !important;
  --n-placeholder-color: #999 !important;
}

.login-card :deep(.n-input .n-input__input-el),
.login-card :deep(.n-input .n-input__textarea-el) {
  color: #1a1a1a !important;
}

/* 切换登录/注册按钮 */
.switch-btn {
  color: #1a3a5c !important;
}

.switch-btn:hover {
  color: #2c5282 !important;
}

.login-card :deep(.n-button--text-type) {
  color: #1a3a5c !important;
}

.login-card :deep(.n-button--text-type:hover) {
  color: #2c5282 !important;
}

.login-card :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #1a3a5c 0%, #2c5282 100%);
  border: none;
  font-weight: 500;
}

.login-card :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #2c5282 0%, #3d6898 100%);
}

/* 金色装饰点 */
.gold-dot {
  position: absolute;
  width: 8px;
  height: 8px;
  background: radial-gradient(circle, #d4af37, #b8960c);
  border-radius: 50%;
  box-shadow: 0 0 10px rgba(212, 175, 55, 0.6);
  animation: sparkle 3s ease-in-out infinite;
}

.gold-dot:nth-child(1) { top: 15%; left: 10%; animation-delay: 0s; }
.gold-dot:nth-child(2) { top: 25%; right: 15%; animation-delay: 0.5s; }
.gold-dot:nth-child(3) { bottom: 30%; left: 20%; animation-delay: 1s; }
.gold-dot:nth-child(4) { bottom: 20%; right: 10%; animation-delay: 1.5s; }
.gold-dot:nth-child(5) { top: 40%; left: 5%; animation-delay: 2s; }

@keyframes sparkle {
  0%, 100% { opacity: 0.4; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.2); }
}
</style>
