<template>
  <div class="max-w-6xl mx-auto">
    <!-- 顶部 -->
    <div class="bg-white rounded-lg shadow-md p-6">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold">{{ isAdmin ? '菜品管理' : '菜品列表' }}</h2>
        <button v-if="isAdmin" @click="openCreateForm"
                class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700">
          + 添加菜品
        </button>
      </div>

      <!-- 加载/空态 -->
      <div v-if="loading" class="text-center py-10">加载中...</div>
      <div v-else-if="dishes.length === 0" class="text-center py-10 text-gray-500">暂无菜品</div>

      <!-- 列表 -->
      <div v-else>
        <!-- 普通用户 -->
        <div v-if="!isAdmin" class="grid md:grid-cols-3 gap-6">
          <DishCard v-for="d in dishes" :key="d.did" :dish="d" />
        </div>

        <!-- 管理员 -->
        <div v-else>
          <h3 class="text-lg font-semibold mb-1">已上架</h3>
          <div v-if="availableDishes.length" class="grid md:grid-cols-3 gap-6 mb-6">
            <DishCard v-for="d in availableDishes" :key="d.did" :dish="d" />
          </div>
          <div v-else class="text-sm text-gray-400 mb-6">暂无已上架菜品</div>

          <h3 class="text-lg font-semibold mb-1">已下架</h3>
          <div v-if="unavailableDishes.length" class="grid md:grid-cols-3 gap-6 opacity-50">
            <DishCard v-for="d in unavailableDishes" :key="d.did" :dish="d" />
          </div>
          <div v-else class="text-sm text-gray-400">暂无已下架菜品</div>
        </div>
      </div>
    </div>

    <!-- 创建弹窗 -->
    <div v-if="showCreateForm" class="bg-white rounded-lg shadow-md p-6 mt-8">
      <!-- 创建表单 -->
      <form @submit.prevent="submitCreate" class="space-y-4">
        <div>
          <label class="block text-sm font-medium mb-1">菜品名称 <span class="text-red-500">*</span></label>
          <input v-model="newDish.dname" type="text" required class="w-full px-3 py-2 border rounded" />
        </div>
        <div>
          <label class="block text-sm font-medium mb-1">价格 <span class="text-red-500">*</span></label>
          <input v-model.number="newDish.price" type="number" min="0.01" step="0.01" required class="w-full px-3 py-2 border rounded" />
        </div>
        <div>
          <div class="flex justify-between items-center mb-2">
            <label class="block text-sm font-medium">原材料 <span class="text-red-500">*</span></label>
            <button type="button" @click="addIngredientRow" class="text-primary-600 text-sm hover:underline">+ 添加</button>
          </div>
          <div v-if="ingredientRows.length === 0" class="text-sm text-gray-400">请至少添加一项原材料</div>
          <div v-for="(row, idx) in ingredientRows" :key="row.id" class="grid grid-cols-12 gap-2 mb-2 items-center">
            <select v-model="row.iid" required class="col-span-6 px-3 py-2 border rounded">
              <option value="" disabled>选择食材</option>
              <option v-for="ing in ingredientOptions" :key="ing.iid" :value="ing.iid">{{ ing.iname }}</option>
            </select>
            <input v-model.number="row.weight" type="number" min="0.01" step="0.01" required placeholder="克重" class="col-span-4 px-3 py-2 border rounded" />
            <button type="button" @click="removeIngredientRow(idx)" class="col-span-2 text-red-600 hover:underline text-sm">删除</button>
          </div>
        </div>
        <div class="flex justify-end space-x-2 pt-2">
          <button type="button" @click="closeCreateForm" class="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300">取消</button>
          <button type="submit" :disabled="creating" class="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700 disabled:bg-gray-400">{{ creating ? '创建中...' : '创建' }}</button>
        </div>
      </form>
      <p v-if="message" :class="messageType==='error'?'text-red-600':'text-green-600'" class="mt-2">{{ message }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineComponent } from 'vue'
import { dishAPI, ingredientAPI } from '../api/api'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

/* ------- 状态 ------- */
const router = useRouter()
const authStore = useAuthStore()
const isAdmin = computed(() => authStore.user?.role === 'admin')

const dishes   = ref([])
const loading  = ref(false)
// 创建弹窗相关
const showCreateForm = ref(false)
const creating = ref(false)
const message = ref('')
const messageType = ref('success')

const newDish = ref({ dname: '', price: 0 })
const ingredientRows = ref([])
const ingredientOptions = ref([])

/* ------- 计算 ------- */
const availableDishes   = computed(() => dishes.value.filter(d => d.available))
const unavailableDishes = computed(() => dishes.value.filter(d => !d.available))

/* ------- 加载 ------- */
async function loadIngredients(){
  try{
    const res = await ingredientAPI.getAll()
    ingredientOptions.value = res.data || []
  }catch(e){
    ingredientOptions.value = []
    showMsg('加载食材失败: '+(e.response?.data?.detail||e.message),'error')
  }
}

async function loadDishes(){
  loading.value = true
  try{
     const res = await dishAPI.getAll(!isAdmin.value)
     console.log('Dishes API =>', res.data)
     dishes.value = res.data || []
  }finally{ loading.value = false }
}
import { watch } from 'vue'

/* ------- 表单辅助函数 ------- */
function showMsg(msg, type = 'success') {
  message.value = msg
  messageType.value = type
  setTimeout(() => (message.value = ''), 3000)
}

function openCreateForm () {
  loadIngredients()
  ingredientRows.value = []
  newDish.value = { dname: '', price: 0 }
  showCreateForm.value = true
}
function closeCreateForm () {
  showCreateForm.value = false
}
function addIngredientRow () {
  ingredientRows.value.push({ id: Date.now() + Math.random().toString(36).slice(2), iid: '', weight: 0 })
}
function removeIngredientRow (idx) {
  ingredientRows.value.splice(idx, 1)
}

async function submitCreate () {
  if (!newDish.value.dname || newDish.value.price <= 0) return showMsg('请填写完整的菜品信息', 'error')
  const ingredients = ingredientRows.value.filter(r => r.iid && r.weight && r.weight > 0)
  if (ingredients.length === 0) return showMsg('请至少添加一项原材料', 'error')
  creating.value = true
  try {
    await dishAPI.create({ ...newDish.value, ingredients })
    showMsg('创建成功！', 'success')
    closeCreateForm()
    await loadDishes()
  } catch (e) {
    showMsg('创建失败: ' + (e.response?.data?.detail || e.message), 'error')
  } finally {
    creating.value = false
  }
}

onMounted(loadDishes)
watch(isAdmin, () => {
  // 角色信息异步加载完成后重新拉一次
  loadDishes()
})

/* ------- 子卡片组件 ------- */
const DishCard = defineComponent({
  props:{ dish:Object },
  setup(props){
    const updating = ref(false)
    const toggle = async () =>{
      updating.value = true
      await dishAPI.updateAvailability(props.dish.did, !props.dish.available)
      await loadDishes()
      updating.value = false
    }
    const addToCart = () => router.push({ path:'/create-order', query:{ did: props.dish.did }})
    return { isAdmin, updating, toggle, addToCart }
  },
  template: `
    <div class="border border-gray-200 rounded-lg p-4 hover:shadow-lg">
      <div class="flex justify-between items-start mb-2">
        <h3 class="text-xl font-semibold">{{ dish.dname }}</h3>
        <span v-if="isAdmin" :class="dish.available ? 'bg-green-100 text-green-800':'bg-red-100 text-red-800'"
              class="px-2 py-0.5 rounded text-xs font-medium">
          {{ dish.available ? '已上架' : '已下架' }}
        </span>
      </div>
      <p class="text-2xl font-bold text-primary-600 mb-4">¥{{ dish.price }}</p>
      <div class="flex justify-between items-center">
        <span class="text-xs text-gray-500">{{ dish.did.substring(0,8) }}...</span>
        <!-- 学生按钮 -->
        <button v-if="!isAdmin && dish.available" @click="addToCart"
                class="px-3 py-1 bg-primary-600 text-white rounded text-sm">加入购物车</button>
        <!-- 管理员按钮 -->
        <button v-if="isAdmin" @click="toggle" :disabled="updating"
                :class="dish.available ? 'bg-red-600':'bg-green-600'"
                class="px-3 py-1 text-white rounded text-sm">
          {{ dish.available ? '下架':'上架' }}
        </button>
      </div>
    </div>`
})
</script>