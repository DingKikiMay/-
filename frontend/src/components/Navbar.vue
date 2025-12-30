<template>
  <nav class="bg-white shadow-lg">
    <div class="container mx-auto px-4">
      <div class="flex justify-between items-center py-4">
        <router-link to="/" class="text-2xl font-bold text-primary-600">
          校园食堂系统
        </router-link>
        <div class="flex items-center space-x-4">
          <!-- 学生菜单 -->
          <template v-if="user?.role === 'student'">
            <router-link to="/dishes" class="text-gray-700 hover:text-primary-600">菜品</router-link>
            <router-link to="/create-order" class="text-gray-700 hover:text-primary-600">下单</router-link>
            <router-link to="/my-orders" class="text-gray-700 hover:text-primary-600">我的订单</router-link>
            <router-link to="/nutrition-report" class="text-gray-700 hover:text-primary-600">营养报告</router-link>
          </template>
          
          <!-- 管理员菜单 -->
          <template v-if="user?.role === 'admin'">
            <router-link to="/admin-dashboard" class="text-gray-700 hover:text-primary-600">仪表板</router-link>
            <router-link to="/admin/users" class="text-gray-700 hover:text-primary-600">用户管理</router-link>
            <router-link to="/dishes" class="text-gray-700 hover:text-primary-600">菜品管理</router-link>
            <router-link to="/preparation" class="text-gray-700 hover:text-primary-600">备料预测</router-link>
          </template>
          
          <div v-if="user" class="flex items-center space-x-2 ml-4 pl-4 border-l">
            <span class="text-gray-700">{{ user.uname }}</span>
            <span class="text-xs px-2 py-1 rounded" :class="user.role === 'admin' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'">
              {{ user.role === 'admin' ? '管理员' : '学生' }}
            </span>
            <button
              @click="handleLogout"
              class="px-3 py-1 bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
            >
              退出
            </button>
          </div>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

