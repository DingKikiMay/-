<template>
  <div class="max-w-6xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold">备料预测</h2>
        <div class="flex items-center space-x-4">
          <label class="text-sm font-medium text-gray-700">预测天数:</label>
          <select
            v-model="days"
            @change="loadPreparation"
            class="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option :value="3">3天</option>
            <option :value="7">7天</option>
            <option :value="14">14天</option>
            <option :value="30">30天</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="text-center py-12">加载中...</div>
      <div v-else-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
        {{ error }}
      </div>
      <div v-else-if="ingredients.length === 0" class="text-center py-12">
        <p class="text-gray-500 mb-2">未来{{ days }}天暂无已确认的订单，无需备料</p>
        <p class="text-sm text-gray-400 mb-4">提示：请先在"订单管理"中确认订单，备料预测将基于已确认的订单计算</p>
        <router-link
          to="/admin/orders"
          class="inline-block px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
        >
          前往订单管理
        </router-link>
      </div>
      <div v-else>
        <div class="mb-4 text-sm text-gray-600">
          共需要 {{ ingredients.length }} 种食材
        </div>
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">食材名称</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">需要重量</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">单位</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="ingredient in ingredients" :key="ingredient.iid">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {{ ingredient.iname }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ (ingredient.required_g || 0).toFixed(2) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  克 (g)
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="mt-6 p-4 bg-gray-50 rounded-lg">
          <p class="text-sm text-gray-600">
            <strong>说明：</strong>以上数据基于未来{{ days }}天内所有<strong>已确认</strong>的订单计算得出。请先在"订单管理"中确认订单。
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { nutritionAPI } from '../api/api'

const days = ref(7)
const ingredients = ref([])
const loading = ref(false)
const error = ref('')

const loadPreparation = async () => {
  loading.value = true
  error.value = ''
  try {
    const response = await nutritionAPI.getPreparation(days.value)
    // 确保数据格式正确
    if (response.data && response.data.ingredients) {
      ingredients.value = response.data.ingredients
    } else if (Array.isArray(response.data)) {
      ingredients.value = response.data
    } else {
      ingredients.value = []
    }
  } catch (err) {
    console.error('备料预测错误:', err)
    error.value = '加载备料预测失败: ' + (err.response?.data?.detail || err.message || '未知错误')
    ingredients.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadPreparation()
})
</script>

