import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
console.log('API Base URL:', API_BASE_URL)

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
}, Promise.reject)

api.interceptors.response.use((r) => r, (error) => {
  if (error.response?.status === 401) {
    const path = window.location.pathname
    if (!path.startsWith('/login')) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      setTimeout(() => { window.location.href = '/login' }, 100)
    }
  }
  return Promise.reject(error)
})

export const userAPI = {
  getAll: () => api.get('/api/users/'),
  getById: (uid) => api.get(`/api/users/${uid}`),
  create: (u) => api.post('/api/users/', u),
}
export const dishAPI = {
  getAll: (availableOnly=false) => api.get(`/api/dishes/${availableOnly?'?available_only=true':''}`),
  getById: (did) => api.get(`/api/dishes/${did}`),
  create: (d) => api.post('/api/dishes/', d),
  updateAvailability: (did,a) => api.put(`/api/dishes/${did}/availability?available=${a}`),
}
export const ingredientAPI = {
  getAll: () => api.get('/api/ingredients/'),
}
export const orderAPI = {
  create: (o) => api.post('/api/orders/', o),
  getById: (oid)=>api.get(`/api/orders/${oid}`),
  getByUser:(uid)=>api.get(`/api/orders/user/${uid}`),
  getAll:(status)=>api.get(`/api/orders/admin/list${status?`?status=${status}`:''}`),
  updateStatus:(oid,s)=>api.put(`/api/orders/${oid}/status`,{status:s}),
  getQRCode:(oid)=>api.get(`/api/orders/${oid}/qr-code`),
}
export const nutritionAPI={
  getOrderByNutrition:(oid)=>api.get(`/api/nutrition/order/${oid}`),
  getPreparation:(days=7)=>api.get(`/api/nutrition/preparation?days=${days}`),
  getUserDailyNutrition:(date)=>api.get(`/api/nutrition/user/daily?date=${date}`),
}
export const authAPI={
  login:(u,p)=>api.post('/api/auth/login',{username:u,password:p}),
  getMe:()=>api.get('/api/auth/me'),
}
export default api
