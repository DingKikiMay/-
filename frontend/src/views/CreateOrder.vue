<template>
  <div class="max-w-4xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6 mb-6">
      <h2 class="text-2xl font-bold mb-4">创建订单</h2>

      <!-- 订单表单 -->
      <form @submit.prevent="handleCreateOrder" v-if="user">
        <div class="mb-6">
          <label class="block text-sm font-medium text-gray-700 mb-2">订单日期</label>
          <input
            v-model="orderForm.odate"
            type="date"
            required
            :min="today"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div class="mb-6">
          <label class="block text-sm font-medium text-gray-700 mb-2">餐次</label>
          <select
            v-model="orderForm.meal_slot"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">请选择餐次</option>
            <option value="lunch">午餐</option>
            <option value="dinner">晚餐</option>
          </select>
        </div>

        <!-- 订单项列表 -->
        <div class="mb-6">
          <div class="flex justify-between items-center mb-4">
            <h3 class="text-lg font-semibold">订单项</h3>
            <button
              type="button"
              @click="showDishSelector = true"
              class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
            >
              + 添加菜品
            </button>
          </div>

          <div v-if="orderForm.items.length === 0" class="text-center py-8 text-gray-500">
            请添加菜品到订单
          </div>
          <div v-else class="space-y-3">
            <div
              v-for="(item, index) in orderForm.items"
              :key="index"
              class="border border-gray-200 rounded-lg p-4"
            >
              <div class="flex justify-between items-start mb-2">
                <div>
                  <p class="font-semibold">{{ getDishName(item.did) }}</p>
                  <p class="text-sm text-gray-500">单价: ¥{{ getDishPrice(item.did) }}</p>
                </div>
                <button
                  type="button"
                  @click="removeItem(index)"
                  class="text-red-600 hover:text-red-800"
                >
                  删除
                </button>
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div>
                  <label class="block text-sm font-medium text-gray-700 mb-1">数量</label>
                  <input
                    v-model.number="item.qty"
                    type="number"
                    min="1"
                    required
                    class="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
                <div>
                  <label class="block text-sm font-medium text-gray-700 mb-1">备注</label>
                  <input
                    v-model="item.note"
                    type="text"
                    class="w-full px-3 py-2 border border-gray-300 rounded-md"
                    placeholder="可选"
                  />
                </div>
              </div>
              <p class="text-right mt-2 text-sm text-gray-600">
                小计: ¥{{ (getDishPrice(item.did) * item.qty).toFixed(2) }}
              </p>
            </div>
          </div>
        </div>

        <!-- 总价 -->
        <div class="mb-6 p-4 bg-gray-50 rounded-lg">
          <div class="flex justify-between items-center">
            <span class="text-lg font-semibold">总价:</span>
            <span class="text-2xl font-bold text-primary-600">¥{{ totalPrice.toFixed(2) }}</span>
          </div>
        </div>

        <button
          type="submit"
          :disabled="orderForm.items.length === 0 || creating"
          class="w-full px-4 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {{ creating ? '创建中...' : '提交订单' }}
        </button>
      </form>

      <div v-if="message" :class="messageType === 'error' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'" class="p-3 rounded mt-4">
        {{ message }}
      </div>
    </div>

    <!-- 菜品选择器 -->
    <div v-if="showDishSelector" class="bg-white rounded-lg shadow-md p-6">
      <div class="flex justify-between items-center mb-4">
        <h3 class="text-xl font-semibold">选择菜品</h3>
        <button
          @click="showDishSelector = false"
          class="text-gray-500 hover:text-gray-700"
        >
          ✕
        </button>
      </div>
      <div v-if="dishesLoading" class="text-center py-8">加载中...</div>
      <div v-else class="grid md:grid-cols-3 gap-4">
        <div
          v-for="dish in availableDishes"
          :key="dish.did"
          @click="addItem(dish)"
          class="border border-gray-200 rounded-lg p-4 cursor-pointer hover:border-primary-500 hover:shadow-md transition"
        >
          <h4 class="font-semibold">{{ dish.dname }}</h4>
          <p class="text-primary-600 font-bold">¥{{ dish.price }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { orderAPI, dishAPI } from '../api/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const user = computed(() => authStore.user)
const today = new Date().toISOString().split('T')[0]

const orderForm = ref({
  odate: today,
  meal_slot: '',
  items: []
})

const dishes = ref([])
const availableDishes = ref([])
const dishesLoading = ref(false)
const showDishSelector = ref(false)
const creating = ref(false)
const message = ref('')
const messageType = ref('success')

const totalPrice = computed(() => {
  return orderForm.value.items.reduce((sum, item) => {
    const price = getDishPrice(item.did)
    return sum + (price * item.qty)
  }, 0)
})

const loadDishes = async () => {
  dishesLoading.value = true
  try {
    // 学生只看到已上架的菜品
    const response = await dishAPI.getAll(true)
    // FastAPI直接返回数据，不需要response.data.data
    dishes.value = response.data || []
    availableDishes.value = response.data || []
  } catch (error) {
    showMessage('加载菜品失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    dishesLoading.value = false
  }
}

const getDishName = (did) => {
  const dish = dishes.value.find(d => d.did === did)
  return dish ? dish.dname : '未知菜品'
}

const getDishPrice = (did) => {
  const dish = dishes.value.find(d => d.did === did)
  return dish ? parseFloat(dish.price) : 0
}

const addItem = (dish) => {
  // 检查是否已存在
  const existingIndex = orderForm.value.items.findIndex(item => item.did === dish.did)
  if (existingIndex >= 0) {
    orderForm.value.items[existingIndex].qty += 1
  } else {
    orderForm.value.items.push({
      did: dish.did,
      qty: 1,
      note: ''
    })
  }
  showDishSelector.value = false
}

const removeItem = (index) => {
  orderForm.value.items.splice(index, 1)
}

const handleCreateOrder = async () => {
  if (!user.value) {
    showMessage('请先登录', 'error')
    return
  }

  if (orderForm.value.items.length === 0) {
    showMessage('请至少添加一个菜品', 'error')
    return
  }

  // 检查 token 是否存在
  const token = localStorage.getItem('access_token')
  if (!token) {
    showMessage('登录已过期，请重新登录', 'error')
    setTimeout(() => {
      router.push('/login')
    }, 2000)
    return
  }

  creating.value = true
  const startTime = Date.now()
  try {
    const orderData = {
      uid: user.value.uid,  // 确保是字符串格式的 UUID
      odate: orderForm.value.odate,
      meal_slot: orderForm.value.meal_slot,
      items: orderForm.value.items
    }

    console.log('创建订单，数据:', orderData)
    console.log('Token 存在:', !!token)
    console.log('开始时间:', new Date().toISOString())

    const response = await orderAPI.create(orderData)
    const endTime = Date.now()
    console.log('订单创建耗时:', (endTime - startTime) / 1000, '秒')
    console.log('订单创建响应:', response.data)
    
    if (response.data && response.data.oid) {
      showMessage('订单创建成功！', 'success')
      // 延迟跳转，确保消息显示
      setTimeout(() => {
        const orderId = response.data.oid
        console.log('跳转到订单详情页:', `/order/${orderId}`)
        router.push(`/order/${orderId}`)
      }, 1500)
    } else {
      console.warn('订单创建成功，但响应数据不完整:', response.data)
      showMessage('订单创建成功，但未返回订单ID', 'success')
      // 跳转到订单列表
      setTimeout(() => {
        router.push('/my-orders')
      }, 1500)
    }
  } catch (error) {
    console.error('创建订单错误:', error)
    console.error('错误响应:', error.response)
    console.error('错误代码:', error.code)
    console.error('错误消息:', error.message)
    
    let errorMsg = '创建订单失败'
    
    // 处理不同类型的错误
    if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK' || error.message === 'Network Error') {
      errorMsg = '无法连接到服务器，请检查后端服务是否运行（http://localhost:8000）'
    } else if (error.response) {
      // 服务器返回了响应，但有错误状态码
      errorMsg = error.response.data?.detail || error.response.statusText || `服务器错误 (${error.response.status})`
      
      // 如果是 401 错误，提示用户重新登录
      if (error.response.status === 401) {
        errorMsg = '登录已过期，请重新登录'
        setTimeout(() => {
          router.push('/login')
        }, 2000)
        showMessage(errorMsg, 'error')
        return
      }
    } else if (error.request) {
      // 请求已发送但没有收到响应
      errorMsg = '服务器无响应，请检查后端服务是否运行'
    } else {
      // 其他错误
      errorMsg = error.message || '创建订单失败'
    }
    
    showMessage('创建订单失败: ' + errorMsg, 'error')
  } finally {
    creating.value = false
  }
}

const showMessage = (msg, type = 'success') => {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    message.value = ''
  }, 5000)
}

onMounted(async () => {
  await loadDishes()
  
  // 如果URL中有did参数，自动添加到订单
  const did = route.query.did
  if (did) {
    const dish = dishes.value.find(d => d.did === did)
    if (dish) {
      addItem(dish)
    }
  }
})
</script>

