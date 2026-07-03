<template>
  <div class="max-w-4xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6 mb-6">
      <h2 class="text-2xl font-bold mb-4">用户管理</h2>
      
      <!-- 创建用户表单 -->
      <form @submit.prevent="handleCreateUser" class="mb-6">
        <div class="grid md:grid-cols-2 gap-4 mb-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">显示名称 <span class="text-red-500">*</span></label>
            <input
              v-model="newUser.uname"
              type="text"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入用户显示名称"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">登录用户名 <span class="text-red-500">*</span></label>
            <input
              v-model="newUser.username"
              type="text"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入登录用户名"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">密码 <span class="text-red-500">*</span></label>
            <input
              v-model="newUser.password"
              type="password"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入密码"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">角色 <span class="text-red-500">*</span></label>
            <select
              v-model="newUser.role"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="student">学生</option>
              <option value="admin">管理员</option>
            </select>
          </div>
        </div>
        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="creating"
            class="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {{ creating ? '创建中...' : '创建用户' }}
          </button>
        </div>
      </form>

      <div v-if="message" :class="messageType === 'error' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'" class="p-3 rounded mb-4">
        {{ message }}
      </div>
    </div>

    <!-- 用户列表 -->
    <div class="bg-white rounded-lg shadow-md p-6">
      <h3 class="text-xl font-semibold mb-4">用户列表</h3>
      <div v-if="loading" class="text-center py-8">加载中...</div>
      <div v-else-if="users.length === 0" class="text-center py-8 text-gray-500">
        暂无用户，请创建用户
      </div>
      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">用户ID</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">显示名称</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">登录用户名</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">角色</th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="user in users" :key="user.uid">
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ user.uid.substring(0, 8) }}...</td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ user.uname }}</td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ user.username }}</td>
              <td class="px-6 py-4 whitespace-nowrap text-sm">
                <span :class="user.role === 'admin' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'" class="px-2 py-1 rounded text-xs font-medium">
                  {{ user.role === 'admin' ? '管理员' : '学生' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { userAPI } from '../api/api'

const users = ref([])
const loading = ref(false)
const creating = ref(false)
const message = ref('')
const messageType = ref('success')

const newUser = ref({
  uname: '',
  username: '',
  password: '',
  role: 'student'
})

const loadUsers = async () => {
  loading.value = true
  try {
    const response = await userAPI.getAll()
    users.value = response.data || []
  } catch (error) {
    showMessage('加载用户列表失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    loading.value = false
  }
}

const handleCreateUser = async () => {
  if (!newUser.value.uname || !newUser.value.username || !newUser.value.password) {
    showMessage('请填写完整的用户信息', 'error')
    return
  }
  
  creating.value = true
  try {
    // 不发送 uid，让后端自动生成
    const userData = {
      uname: newUser.value.uname,
      username: newUser.value.username,
      password: newUser.value.password,
      role: newUser.value.role
    }
    await userAPI.create(userData)
    showMessage('用户创建成功！', 'success')
    newUser.value = { uname: '', username: '', password: '', role: 'student' }
    await loadUsers()
  } catch (error) {
    showMessage('创建用户失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    creating.value = false
  }
}

const showMessage = (msg, type = 'success') => {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    message.value = ''
  }, 3000)
}

onMounted(() => {
  loadUsers()
})
</script>

