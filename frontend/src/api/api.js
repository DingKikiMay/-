import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// 打印 API 基础 URL，方便调试
console.log('API Base URL:', API_BASE_URL)

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30秒超时（订单创建可能需要更多时间）
})

// 请求拦截器：在每个请求发送前，检查是否存在token，并添加到请求头
api.interceptors.request.use(
  (config) => {
    // 从 localStorage 获取 token（确保每次请求都获取最新的）
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // 注意：不在这里阻止请求，让后端处理认证失败的情况
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器：处理401错误
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // token过期或无效，清除本地存储并跳转到登录页
      // 但不要在登录页面本身触发跳转
      const currentPath = window.location.pathname
      if (currentPath !== '/login' && !currentPath.startsWith('/login')) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
        // 使用 router 而不是直接修改 location，避免重复跳转
        setTimeout(() => {
          window.location.href = '/login'
        }, 100)
      }
    }
    return Promise.reject(error)
  }
)

// 用户API
export const userAPI = {
  getAll: () => api.get('/api/users/'),
  getById: (uid) => api.get(`/api/users/${uid}`),
  create: (user) => api.post('/api/users/', user),
}

// 菜品API
export const dishAPI = {
  getAll: (availableOnly = false) => api.get(`/api/dishes/${availableOnly ? '?available_only=true' : ''}`),
  getById: (did) => api.get(`/api/dishes/${did}`),
  create: (dish) => api.post('/api/dishes/', dish),
  updateAvailability: (did, available) => api.put(`/api/dishes/${did}/availability?available=${available}`),
}

// 订单API
export const orderAPI = {
  create: (order) => api.post('/api/orders/', order),
  getById: (oid) => api.get(`/api/orders/${oid}`),
  getByUser: (uid) => api.get(`/api/orders/user/${uid}`),
  getAll: (status) => api.get(`/api/orders/admin/list${status ? `?status=${status}` : ''}`),
  updateStatus: (oid, status) => api.put(`/api/orders/${oid}/status`, { status }),
}

// 营养分析API
export const nutritionAPI = {
  getOrderByNutrition: (oid) => api.get(`/api/nutrition/order/${oid}`),
  getPreparation: (days = 7) => api.get(`/api/nutrition/preparation?days=${days}`),
  getUserDailyNutrition: (date) => api.get(`/api/nutrition/user/daily?date=${date}`),
}

// 认证API
export const authAPI = {
  login: (username, password) => {
    return api.post('/api/auth/login', {
      username: username,
      password: password
    })
  },
  getMe: () => api.get('/api/auth/me'),
}

export default api

