<template>
  <div class="max-w-6xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6 mb-6">
      <h2 class="text-2xl font-bold mb-4">我的订单</h2>

      <div v-if="user">
        <div v-if="loading" class="text-center py-8">加载中...</div>
        <div v-else-if="orders.length === 0" class="text-center py-8 text-gray-500">
          暂无订单
        </div>
        <div v-else class="space-y-4">
          <div
            v-for="order in orders"
            :key="order.oid"
            class="border border-gray-200 rounded-lg p-4 hover:shadow-md transition"
          >
            <div class="flex justify-between items-start mb-3">
              <div>
                <h3 class="text-lg font-semibold">
                  订单 #{{ order.oid.substring(0, 8) }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ formatDate(order.odate) }} · {{ order.meal_slot === 'lunch' ? '午餐' : '晚餐' }}
                </p>
              </div>
              <div class="text-right">
                <span :class="getStatusClass(order.status)" class="px-3 py-1 rounded-full text-sm font-medium">
                  {{ getStatusText(order.status) }}
                </span>
                <p class="text-sm text-gray-500 mt-1">
                  总价: ¥{{ order.total_price?.toFixed(2) || '0.00' }}
                </p>
              </div>
            </div>
            <div class="flex justify-between items-center">
              <div>
                <p class="text-sm text-gray-600">
                  共 {{ order.items?.length || 0 }} 个菜品
                </p>
              </div>
              <router-link
                :to="`/order/${order.oid}`"
                class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
              >
                查看详情
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { orderAPI } from '../api/api'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const user = computed(() => authStore.user)

const orders = ref([])
const loading = ref(false)

const loadOrders = async () => {
  if (!user.value) return
  
  loading.value = true
  try {
    const response = await orderAPI.getByUser(user.value.uid)
    orders.value = response.data
  } catch (error) {
    console.error('加载订单失败:', error)
  } finally {
    loading.value = false
  }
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

// 监听用户变化，重新加载订单
watch(user, () => {
  loadOrders()
})
</script>

