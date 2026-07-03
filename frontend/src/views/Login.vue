<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow-lg">
      <div>
        <h2 class="mt-6 text-center text-3xl font-extrabold text-gray-900">
          校园食堂系统
        </h2>
        <p class="mt-2 text-center text-sm text-gray-600">
          请登录您的账号
        </p>
      </div>
      <form class="mt-8 space-y-6" @submit.prevent="handleLogin">
        <div class="rounded-md shadow-sm -space-y-px">
          <div>
            <label for="username" class="sr-only">用户名</label>
            <input
              id="username"
              v-model="loginForm.username"
              name="username"
              type="text"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
              placeholder="用户名"
            />
          </div>
          <div>
            <label for="password" class="sr-only">密码</label>
            <input
              id="password"
              v-model="loginForm.password"
              name="password"
              type="password"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
              placeholder="密码"
            />
          </div>
        </div>

        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {{ error }}
        </div>

        <div>
          <button
            type="submit"
            :disabled="loading"
            class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </div>

        <div class="text-sm text-gray-600 text-center">
          <p>默认账号：</p>
          <p>管理员：admin / admin123</p>
          <p>学生：student / student123</p>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authAPI } from '../api/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const loginForm = ref({
  username: '',
  password: ''
})

const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await authAPI.login(loginForm.value.username, loginForm.value.password)
    
    // 确保响应数据存在
    if (!response.data || !response.data.access_token) {
      throw new Error('登录响应数据不完整')
    }
    
    // 存储 token 和用户信息
    const token = response.data.access_token
    const userData = {
      uid: response.data.uid,
      username: response.data.username,
      uname: response.data.uname,
      role: response.data.role
    }
    
    console.log('登录成功，存储 token:', token.substring(0, 20) + '...')
    console.log('用户信息:', userData)
    
    authStore.setAuth(token, userData)
    
    // 验证 token 是否已存储
    const storedToken = localStorage.getItem('access_token')
    if (!storedToken) {
      throw new Error('Token 存储失败')
    }
    
    // 根据角色跳转
    if (response.data.role === 'admin') {
      router.push('/admin-dashboard')
    } else {
      router.push('/')
    }
  } catch (err) {
    console.error('登录错误:', err)
    error.value = err.response?.data?.detail || err.message || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>

