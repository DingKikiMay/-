<template>
  <div class="max-w-6xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6 mb-6">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold">订单管理</h2>
        <div class="flex items-center space-x-4">
          <label class="text-sm font-medium text-gray-700">状态筛选:</label>
          <select
            v-model="statusFilter"
            @change="loadOrders"
            class="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">全部</option>
            <option value="pending">待确认</option>
            <option value="confirmed">已确认</option>
            <option value="served">已完成</option>
            <option value="cancelled">已取消</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="text-center py-12">加载中...</div>
      <div v-else-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
        {{ error }}
      </div>
      <div v-else-if="orders.length === 0" class="text-center py-12 text-gray-500">
        暂无订单
      </div>
      <div v-else class="space-y-4">
        <div
          v-for="order in orders"
          :key="order.oid"
          class="border border-gray-200 rounded-lg p-4 hover:shadow-md transition"
        >
          <div class="flex justify-between items-start mb-4">
            <div>
              <h3 class="text-lg font-semibold">
                订单 #{{ order.oid.substring(0, 8) }}
              </h3>
              <p class="text-sm text-gray-500">
                {{ formatDate(order.odate) }} · {{ order.meal_slot === 'lunch' ? '午餐' : '晚餐' }}
              </p>
              <p class="text-sm text-gray-500">
                用户: {{ order.uid?.substring(0, 8) || '未知' }}
              </p>
            </div>
            <div class="text-right">
              <span :class="getStatusClass(order.status)" class="px-3 py-1 rounded-full text-sm font-medium">
                {{ getStatusText(order.status) }}
              </span>
              <p class="text-sm text-gray-500 mt-1">
                总价: ¥{{ (order.total_price || 0).toFixed(2) }}
              </p>
            </div>
          </div>

          <!-- 订单项 -->
          <div class="mb-4">
            <h4 class="text-sm font-semibold mb-2">订单项:</h4>
            <div class="space-y-1">
              <div
                v-for="(item, index) in order.items"
                :key="index"
                class="text-sm text-gray-600"
              >
                {{ getDishName(item.did) }} × {{ item.qty }} - ¥{{ ((item.unit_price || 0) * item.qty).toFixed(2) }}
              </div>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="flex justify-end space-x-2">
            <router-link
              :to="`/order/${order.oid}`"
              class="px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
            >
              查看详情
            </router-link>
            <button
              v-if="order.status === 'pending'"
              @click="updateOrderStatus(order.oid, 'confirmed')"
              :disabled="updating"
              class="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
            >
              确认订单
            </button>
            <button
              v-if="order.status === 'confirmed'"
              @click="updateOrderStatus(order.oid, 'served')"
              :disabled="updating"
              class="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:bg-gray-400"
            >
              标记完成
            </button>
            <button
              v-if="order.status !== 'cancelled' && order.status !== 'served'"
              @click="updateOrderStatus(order.oid, 'cancelled')"
              :disabled="updating"
              class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 disabled:bg-gray-400"
            >
              取消订单
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { orderAPI, dishAPI } from '../api/api'

const orders = ref([])
const dishes = ref([])
const loading = ref(false)
const updating = ref(false)
const error = ref('')
const statusFilter = ref('')

const loadOrders = async () => {
  loading.value = true
  error.value = ''
  try {
    const response = await orderAPI.getAll(statusFilter.value || undefined)
    orders.value = response.data || []
    
    // 加载所有菜品信息（用于显示名称）
    try {
      const dishesResponse = await dishAPI.getAll()
      dishes.value = dishesResponse.data || []
    } catch (dishErr) {
      console.warn('加载菜品信息失败:', dishErr)
      dishes.value = []
    }
  } catch (err) {
    console.error('加载订单失败:', err)
    error.value = '加载订单失败: ' + (err.response?.data?.detail || err.message)
  } finally {
    loading.value = false
  }
}

const updateOrderStatus = async (oid, newStatus) => {
  if (!confirm(`确定要将订单状态更新为"${getStatusText(newStatus)}"吗？`)) {
    return
  }
  
  updating.value = true
  try {
    await orderAPI.updateStatus(oid, newStatus)
    // 重新加载订单列表
    await loadOrders()
    alert('订单状态更新成功')
  } catch (err) {
    console.error('更新订单状态失败:', err)
    alert('更新订单状态失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    updating.value = false
  }
}

const getDishName = (did) => {
  const dish = dishes.value.find(d => d.did === did)
  return dish ? dish.dname : '未知菜品'
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const getStatusText = (status) => {
  const statusMap = {
    'pending': '待确认',
    'confirmed': '已确认',
    'served': '已完成',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

const getStatusClass = (status) => {
  const classMap = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'confirmed': 'bg-blue-100 text-blue-800',
    'served': 'bg-green-100 text-green-800',
    'cancelled': 'bg-red-100 text-red-800'
  }
  return classMap[status] || 'bg-gray-100 text-gray-800'
}

onMounted(() => {
  loadOrders()
})
</script>

