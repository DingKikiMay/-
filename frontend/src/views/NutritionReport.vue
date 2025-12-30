<template>
  <div class="max-w-6xl mx-auto">
    <div class="bg-white rounded-lg shadow-md p-6 mb-6">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-2xl font-bold">营养摄入分析报告</h2>
        <div class="flex items-center space-x-4">
          <label class="text-sm font-medium text-gray-700">选择日期:</label>
          <input
            v-model="selectedDate"
            type="date"
            @change="loadReport"
            class="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      <div v-if="loading" class="text-center py-12">加载中...</div>
      <div v-else-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
        {{ error }}
      </div>
      <div v-else-if="report">
        <!-- 总营养摄入 -->
        <div class="mb-6">
          <h3 class="text-xl font-semibold mb-4">总营养摄入（{{ report.date }}）</h3>
          <div class="grid md:grid-cols-5 gap-4 mb-4">
            <div class="p-4 bg-gray-50 rounded-lg">
              <p class="text-sm text-gray-500 mb-1">能量</p>
              <p class="text-2xl font-bold">{{ report.total_nutrition.energy.toFixed(2) }}</p>
              <p class="text-xs text-gray-500">kcal</p>
            </div>
            <div class="p-4 bg-gray-50 rounded-lg">
              <p class="text-sm text-gray-500 mb-1">蛋白质</p>
              <p class="text-2xl font-bold">{{ report.total_nutrition.protein.toFixed(2) }}</p>
              <p class="text-xs text-gray-500">g</p>
            </div>
            <div class="p-4 bg-gray-50 rounded-lg">
              <p class="text-sm text-gray-500 mb-1">脂肪</p>
              <p class="text-2xl font-bold">{{ report.total_nutrition.fat.toFixed(2) }}</p>
              <p class="text-xs text-gray-500">g</p>
            </div>
            <div class="p-4 bg-gray-50 rounded-lg">
              <p class="text-sm text-gray-500 mb-1">碳水化合物</p>
              <p class="text-2xl font-bold">{{ report.total_nutrition.carbohydrates.toFixed(2) }}</p>
              <p class="text-xs text-gray-500">g</p>
            </div>
            <div class="p-4 bg-gray-50 rounded-lg">
              <p class="text-sm text-gray-500 mb-1">钠</p>
              <p class="text-2xl font-bold">{{ report.total_nutrition.sodium.toFixed(2) }}</p>
              <p class="text-xs text-gray-500">mg</p>
            </div>
          </div>

          <!-- NRV占比 -->
          <div class="mb-6">
            <h4 class="font-semibold mb-3">NRV占比</h4>
            <div class="space-y-3">
              <div v-for="(percentage, nutrient) in report.nrv_percentages" :key="nutrient">
                <div class="flex justify-between items-center mb-1">
                  <span class="text-sm font-medium">{{ getNutrientName(nutrient) }}</span>
                  <span class="text-sm font-semibold">{{ percentage.toFixed(2) }}%</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-3">
                  <div
                    class="h-3 rounded-full transition-all"
                    :class="percentage > 100 ? 'bg-red-500' : percentage > 80 ? 'bg-yellow-500' : 'bg-green-500'"
                    :style="{ width: Math.min(percentage, 100) + '%' }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 按餐次分析 -->
        <div v-if="report.meals && report.meals.length > 0">
          <h3 class="text-xl font-semibold mb-4">按餐次分析</h3>
          <div class="grid md:grid-cols-2 gap-6">
            <div
              v-for="meal in report.meals"
              :key="meal.meal_slot"
              class="border border-gray-200 rounded-lg p-4"
            >
              <h4 class="font-semibold mb-3">
                {{ meal.meal_slot === 'lunch' ? '午餐' : '晚餐' }}
                <span class="text-sm text-gray-500">({{ meal.orders.length }}个订单)</span>
              </h4>
              
              <div class="grid grid-cols-2 gap-2 mb-3 text-sm">
                <div>
                  <span class="text-gray-500">能量:</span>
                  <span class="font-semibold ml-1">{{ meal.nutrition.energy.toFixed(2) }} kcal</span>
                </div>
                <div>
                  <span class="text-gray-500">蛋白质:</span>
                  <span class="font-semibold ml-1">{{ meal.nutrition.protein.toFixed(2) }} g</span>
                </div>
                <div>
                  <span class="text-gray-500">脂肪:</span>
                  <span class="font-semibold ml-1">{{ meal.nutrition.fat.toFixed(2) }} g</span>
                </div>
                <div>
                  <span class="text-gray-500">碳水化合物:</span>
                  <span class="font-semibold ml-1">{{ meal.nutrition.carbohydrates.toFixed(2) }} g</span>
                </div>
              </div>

              <div class="mt-3">
                <p class="text-xs text-gray-500 mb-2">NRV占比:</p>
                <div class="space-y-1">
                  <div v-for="(pct, nutrient) in meal.nrv_percentages" :key="nutrient" class="flex items-center">
                    <span class="text-xs w-20">{{ getNutrientName(nutrient) }}:</span>
                    <div class="flex-1 bg-gray-200 rounded-full h-2 mx-2">
                      <div
                        class="h-2 rounded-full"
                        :class="pct > 100 ? 'bg-red-500' : pct > 80 ? 'bg-yellow-500' : 'bg-green-500'"
                        :style="{ width: Math.min(pct, 100) + '%' }"
                      ></div>
                    </div>
                    <span class="text-xs w-12 text-right">{{ pct.toFixed(1) }}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { nutritionAPI } from '../api/api'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()
const user = computed(() => authStore.user)

const selectedDate = ref(new Date().toISOString().split('T')[0])
const report = ref(null)
const loading = ref(false)
const error = ref('')

const loadReport = async () => {
  if (!user.value) {
    error.value = '请先登录'
    return
  }
  
  loading.value = true
  error.value = ''
  try {
    const response = await nutritionAPI.getUserDailyNutrition(selectedDate.value)
    report.value = response.data
  } catch (err) {
    error.value = err.response?.data?.detail || '加载报告失败'
  } finally {
    loading.value = false
  }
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
  loadReport()
})
</script>

