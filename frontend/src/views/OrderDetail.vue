<template>
  <div class="max-w-4xl mx-auto">
    <div v-if="loading" class="text-center py-12">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      <p class="mt-2 text-gray-600">加载中...</p>
    </div>
    <div v-else-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
      {{ error }}
      <button @click="loadOrder" class="ml-4 text-red-800 underline">重试</button>
    </div>
    <div v-else-if="order">
      <!-- 订单信息 -->
      <div class="bg-white rounded-lg shadow-md p-6 mb-6">
        <div class="flex justify-between items-start mb-4">
          <div>
            <h2 class="text-2xl font-bold mb-2">订单详情</h2>
            <p class="text-gray-600">订单ID: {{ order.oid }}</p>
          </div>
          <span :class="getStatusClass(order.status)" class="px-3 py-1 rounded-full text-sm font-medium">
            {{ getStatusText(order.status) }}
          </span>
        </div>

        <div class="grid md:grid-cols-2 gap-4 mb-4">
          <div>
            <p class="text-sm text-gray-500">订单日期</p>
            <p class="font-semibold">{{ order.odate ? formatDate(order.odate) : '-' }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">餐次</p>
            <p class="font-semibold">{{ order.meal_slot === 'lunch' ? '午餐' : order.meal_slot === 'dinner' ? '晚餐' : '-' }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">创建时间</p>
            <p class="font-semibold">{{ formatDateTime(order.created_at) }}</p>
          </div>
          <div>
            <p class="text-sm text-gray-500">总价</p>
            <p class="font-semibold text-primary-600 text-xl">¥{{ (order.total_price || 0).toFixed(2) }}</p>
          </div>
        </div>

        <!-- 订单项 -->
        <div class="mt-6" v-if="order.items && order.items.length > 0">
          <h3 class="text-lg font-semibold mb-3">订单项</h3>
          <div class="space-y-3">
            <div
              v-for="(item, index) in order.items"
              :key="index"
              class="border border-gray-200 rounded-lg p-4"
            >
              <div class="flex justify-between items-center">
                <div>
                  <p class="font-semibold">{{ getDishName(item.did) }}</p>
                  <p class="text-sm text-gray-500">数量: {{ item.qty }} · 单价: ¥{{ (item.unit_price || 0).toFixed(2) }}</p>
                  <p v-if="item.note" class="text-sm text-gray-500 mt-1">备注: {{ item.note }}</p>
                </div>
                <p class="font-semibold">¥{{ ((item.unit_price || 0) * item.qty).toFixed(2) }}</p>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="text-center py-4 text-gray-500">
          暂无订单项
        </div>
      </div>

      <!-- 取餐二维码 -->
      <div v-if="order.status === 'confirmed' || order.status === 'served'" class="bg-white rounded-lg shadow-md p-6 mb-6">
        <h3 class="text-xl font-semibold mb-4">取餐二维码</h3>
        <div class="flex flex-col items-center">
          <div v-if="qrLoading" class="py-8">
            <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            <p class="mt-2 text-gray-600">加载二维码中...</p>
          </div>
          <div v-else-if="qrError" class="py-4">
            <p class="text-red-600 mb-2">{{ qrError }}</p>
            <button
              @click="loadQRCode"
              class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
            >
              重试
            </button>
          </div>
          <div v-else-if="qrCode" class="flex flex-col items-center">
            <img :src="`data:image/png;base64,${qrCode}`" alt="取餐二维码" class="border-2 border-gray-300 rounded-lg p-4 mb-4 max-w-xs">
            <p class="text-sm text-gray-600 text-center">请向食堂工作人员出示此二维码完成取餐</p>
          </div>
          <div v-else class="py-4">
            <button
              @click="loadQRCode"
              class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
            >
              加载二维码
            </button>
          </div>
        </div>
      </div>

      <!-- 营养分析 -->
      <div class="bg-white rounded-lg shadow-md p-6 mb-6">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-xl font-semibold">营养分析</h3>
          <button
            @click="loadNutrition"
            :disabled="nutritionLoading"
            class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700 disabled:bg-gray-400"
          >
            {{ nutritionLoading ? '分析中...' : '查看分析' }}
          </button>
        </div>

        <div v-if="nutrition && nutrition.total_nutrition">
          <div class="mb-6">
            <h4 class="font-semibold mb-3">总营养成分</h4>
            <div class="grid md:grid-cols-2 gap-4">
              <div class="p-3 bg-gray-50 rounded">
                <p class="text-sm text-gray-500">能量</p>
                <p class="text-lg font-semibold">{{ (nutrition.total_nutrition.energy || 0).toFixed(2) }} kcal</p>
              </div>
              <div class="p-3 bg-gray-50 rounded">
                <p class="text-sm text-gray-500">蛋白质</p>
                <p class="text-lg font-semibold">{{ (nutrition.total_nutrition.protein || 0).toFixed(2) }} g</p>
              </div>
              <div class="p-3 bg-gray-50 rounded">
                <p class="text-sm text-gray-500">脂肪</p>
                <p class="text-lg font-semibold">{{ (nutrition.total_nutrition.fat || 0).toFixed(2) }} g</p>
              </div>
              <div class="p-3 bg-gray-50 rounded">
                <p class="text-sm text-gray-500">碳水化合物</p>
                <p class="text-lg font-semibold">{{ (nutrition.total_nutrition.carbohydrates || 0).toFixed(2) }} g</p>
              </div>
              <div class="p-3 bg-gray-50 rounded">
                <p class="text-sm text-gray-500">钠</p>
                <p class="text-lg font-semibold">{{ (nutrition.total_nutrition.sodium || 0).toFixed(2) }} mg</p>
              </div>
            </div>
          </div>

          <div v-if="nutrition.nrv_percentages">
            <h4 class="font-semibold mb-3">NRV占比</h4>
            <div class="space-y-3">
              <div v-for="(percentage, nutrient) in nutrition.nrv_percentages" :key="nutrient">
                <div class="flex justify-between items-center mb-1">
                  <span class="text-sm font-medium">{{ getNutrientName(nutrient) }}</span>
                  <span class="text-sm font-semibold">{{ (percentage || 0).toFixed(2) }}%</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2">
                  <div
                    class="bg-primary-600 h-2 rounded-full transition-all"
                    :style="{ width: Math.min(percentage || 0, 100) + '%' }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div v-else-if="nutrition && !nutrition.total_nutrition" class="text-center py-4 text-gray-500">
          暂无营养数据
        </div>
      </div>
    </div>
    <div v-else class="text-center py-12">
      <p class="text-gray-500">订单数据加载失败</p>
      <button @click="loadOrder" class="mt-4 px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700">
        重新加载
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { orderAPI, nutritionAPI, dishAPI } from '../api/api'

const route = useRoute()
// 从路由参数获取订单ID，确保是字符串格式
const oid = computed(() => {
  const param = route.params.oid
  if (typeof param === 'string') {
    return param
  }
  return String(param || '')
})

const order = ref(null)
const nutrition = ref(null)
const dishes = ref([])
const loading = ref(false)
const nutritionLoading = ref(false)
const error = ref('')
const qrCode = ref('')
const qrLoading = ref(false)
const qrError = ref('')

const loadOrder = async () => {
  const orderId = oid.value
  if (!orderId) {
    error.value = '订单ID无效'
    loading.value = false
    return Promise.resolve()
  }
  
  loading.value = true
  error.value = ''
  order.value = null
  
  try {
    console.log('加载订单，订单ID:', orderId)
    const response = await orderAPI.getById(orderId)
    console.log('订单响应:', response)
    console.log('订单数据:', response.data)
    
    if (!response || !response.data) {
      throw new Error('订单数据为空')
    }
    
    order.value = response.data
    
    // 确保 items 存在
    if (!order.value.items) {
      order.value.items = []
    }
    
    // 如果没有总价，计算总价
    if (!order.value.total_price && order.value.items && order.value.items.length > 0) {
      order.value.total_price = order.value.items.reduce((sum, item) => {
        return sum + ((item.unit_price || 0) * (item.qty || 0))
      }, 0)
    }
    
    // 加载所有菜品信息（用于显示名称）
    try {
      const dishesResponse = await dishAPI.getAll(true) // 只获取已上架的菜品
      dishes.value = dishesResponse.data || []
    } catch (dishErr) {
      console.warn('加载菜品信息失败:', dishErr)
      // 菜品信息加载失败不影响订单显示
      dishes.value = []
    }
  } catch (err) {
    console.error('加载订单失败:', err)
    console.error('错误详情:', err.response)
    console.error('错误堆栈:', err.stack)
    error.value = '加载订单失败: ' + (err.response?.data?.detail || err.message || '未知错误')
    order.value = null
  } finally {
    loading.value = false
  }
}

const loadNutrition = async () => {
  nutritionLoading.value = true
  try {
    const orderId = oid.value
    console.log('加载营养分析，订单ID:', orderId)
    const response = await nutritionAPI.getOrderByNutrition(orderId)
    console.log('营养分析响应:', response.data)
    nutrition.value = response.data
  } catch (err) {
    console.error('加载营养分析失败:', err)
    console.error('错误详情:', err.response)
    const errorMsg = err.response?.data?.detail || err.message || '未知错误'
    alert('加载营养分析失败: ' + errorMsg)
  } finally {
    nutritionLoading.value = false
  }
}

const loadQRCode = async () => {
  if (!order.value || (order.value.status !== 'confirmed' && order.value.status !== 'served')) {
    return
  }
  
  qrLoading.value = true
  qrError.value = ''
  qrCode.value = ''
  
  try {
    const orderId = oid.value
    console.log('加载二维码，订单ID:', orderId)
    const response = await orderAPI.getQRCode(orderId)
    console.log('二维码响应:', response.data)
    if (response.data && response.data.qr_code) {
      qrCode.value = response.data.qr_code
    } else {
      throw new Error('二维码数据为空')
    }
  } catch (err) {
    console.error('加载二维码失败:', err)
    console.error('错误详情:', err.response)
    qrError.value = err.response?.data?.detail || err.message || '加载二维码失败'
  } finally {
    qrLoading.value = false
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

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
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

const getNutrientName = (nutrient) => {
  const nameMap = {
    'energy': '能量',
    'protein': '蛋白质',
    'fat': '脂肪',
    'carbohydrates': '碳水化合物',
    'sodium': '钠'
  }
  return nameMap[nutrient] || nutrient
}

onMounted(() => {
  const orderId = oid.value
  if (!orderId) {
    error.value = '订单ID无效'
    loading.value = false
    return
  }
  console.log('订单详情页加载，订单ID:', orderId)
  loadOrder().then(() => {
    // 如果订单已确认或已完成，自动加载二维码
    if (order.value && (order.value.status === 'confirmed' || order.value.status === 'served')) {
      loadQRCode()
    }
  })
})
</script>

