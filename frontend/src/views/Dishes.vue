<template>
  <div class="max-w-6xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-2xl font-bold">{{ isAdmin ? '菜品管理' : '菜品列表' }}</h2>
        <div v-if="isAdmin" class="flex items-center space-x-4">
          <button
            @click="showCreateForm = true"
            class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
          >
            + 添加菜品
          </button>
        </div>
      </div>
      
      <div v-if="loading" class="text-center py-8">加载中...</div>
      <div v-else-if="dishes.length === 0" class="text-center py-8 text-gray-500">
        暂无菜品
      </div>
      <div v-else class="grid md:grid-cols-3 gap-6">
        <div
          v-for="dish in dishes"
          :key="dish.did"
          class="border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-shadow"
          :class="{ 'opacity-50': isAdmin && !dish.available }"
        >
          <div class="flex justify-between items-start mb-2">
            <h3 class="text-xl font-semibold">{{ dish.dname }}</h3>
            <span
              v-if="isAdmin"
              :class="dish.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'"
              class="px-2 py-1 rounded text-xs font-medium"
            >
              {{ dish.available ? '已上架' : '已下架' }}
            </span>
          </div>
          <p class="text-2xl font-bold text-primary-600 mb-4">¥{{ dish.price }}</p>
          <div class="flex justify-between items-center">
            <span class="text-sm text-gray-500">ID: {{ dish.did.substring(0, 8) }}...</span>
            <!-- 学生：加入购物车 -->
            <button
              v-if="!isAdmin && dish.available"
              @click="addToCart(dish)"
              class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
            >
              加入购物车
            </button>
            <!-- 管理员：上架/下架 -->
            <div v-if="isAdmin" class="flex space-x-2">
              <button
                v-if="dish.available"
                @click="updateAvailability(dish.did, false)"
                :disabled="updating"
                class="px-3 py-1 bg-red-600 text-white rounded hover:bg-red-700 disabled:bg-gray-400 text-sm"
              >
                下架
              </button>
              <button
                v-else
                @click="updateAvailability(dish.did, true)"
                :disabled="updating"
                class="px-3 py-1 bg-green-600 text-white rounded hover:bg-green-700 disabled:bg-gray-400 text-sm"
              >
                上架
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建菜品表单（管理员） -->
    <div v-if="showCreateForm" class="bg-white rounded-lg shadow-md p-6 mt-6">
      <h3 class="text-xl font-bold mb-4">添加新菜品</h3>
      <form @submit.prevent="createDish" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">菜品名称 <span class="text-red-500">*</span></label>
          <input
            v-model="newDish.dname"
            type="text"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="请输入菜品名称"
          />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">价格 <span class="text-red-500">*</span></label>
          <input
            v-model.number="newDish.price"
            type="number"
            step="0.01"
            min="0.01"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="0.00"
          />
        </div>
        <div class="flex justify-end space-x-2">
          <button
            type="button"
            @click="showCreateForm = false"
            class="px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
          >
            取消
          </button>
          <button
            type="submit"
            :disabled="creating"
            class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700 disabled:bg-gray-400"
          >
            {{ creating ? '创建中...' : '创建菜品' }}
          </button>
        </div>
      </form>
      <div v-if="message" :class="messageType === 'error' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'" class="p-3 rounded mt-4">
        {{ message }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { dishAPI } from '../api/api'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const isAdmin = computed(() => authStore.user?.role === 'admin')

const dishes = ref([])
const loading = ref(false)
const updating = ref(false)
const creating = ref(false)
const showCreateForm = ref(false)
const message = ref('')
const messageType = ref('success')

const newDish = ref({
  dname: '',
  price: 0
})

const loadDishes = async () => {
  loading.value = true
  try {
    // 学生只看到已上架的菜品，管理员看到所有菜品
    const response = await dishAPI.getAll(!isAdmin.value)
    dishes.value = response.data || []
  } catch (error) {
    console.error('加载菜品失败:', error)
    showMessage('加载菜品失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    loading.value = false
  }
}

const addToCart = (dish) => {
  router.push({
    path: '/create-order',
    query: { did: dish.did }
  })
}

const updateAvailability = async (did, available) => {
  updating.value = true
  try {
    await dishAPI.updateAvailability(did, available)
    showMessage(`菜品已${available ? '上架' : '下架'}`, 'success')
    await loadDishes()
  } catch (error) {
    showMessage('更新失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    updating.value = false
  }
}

const createDish = async () => {
  if (!newDish.value.dname || !newDish.value.price || newDish.value.price <= 0) {
    showMessage('请填写完整的菜品信息', 'error')
    return
  }
  
  creating.value = true
  try {
    // 不发送 did，让后端自动生成
    const dishData = {
      dname: newDish.value.dname,
      price: newDish.value.price
    }
    await dishAPI.create(dishData)
    showMessage('菜品创建成功！', 'success')
    newDish.value = { dname: '', price: 0 }
    showCreateForm.value = false
    await loadDishes()
  } catch (error) {
    showMessage('创建失败: ' + (error.response?.data?.detail || error.message), 'error')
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
  loadDishes()
})
</script>


