import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Home from '../views/Home.vue'
import Users from '../views/Users.vue'
import Dishes from '../views/Dishes.vue'
import CreateOrder from '../views/CreateOrder.vue'
import MyOrders from '../views/MyOrders.vue'
import OrderDetail from '../views/OrderDetail.vue'
import Preparation from '../views/Preparation.vue'
import NutritionReport from '../views/NutritionReport.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/dishes',
    name: 'Dishes',
    component: Dishes,
    meta: { requiresAuth: true }
  },
  {
    path: '/create-order',
    name: 'CreateOrder',
    component: CreateOrder,
    meta: { requiresAuth: true, roles: ['student', 'admin'] }
  },
  {
    path: '/my-orders',
    name: 'MyOrders',
    component: MyOrders,
    meta: { requiresAuth: true }
  },
  {
    path: '/order/:oid',
    name: 'OrderDetail',
    component: OrderDetail,
    meta: { requiresAuth: true }
  },
  {
    path: '/nutrition-report',
    name: 'NutritionReport',
    component: NutritionReport,
    meta: { requiresAuth: true, roles: ['student', 'admin'] }
  },
  {
    path: '/admin-dashboard',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, roles: ['admin'] }
  },
  {
    path: '/preparation',
    name: 'Preparation',
    component: Preparation,
    meta: { requiresAuth: true, roles: ['admin'] }
  },
      {
        path: '/admin/users',
        name: 'Users',
        component: Users,
        meta: { requiresAuth: true, roles: ['admin'] }
      },
      {
        path: '/admin/orders',
        name: 'AdminOrders',
        component: () => import('../views/AdminOrders.vue'),
        meta: { requiresAuth: true, roles: ['admin'] }
      }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const requiresAuth = to.meta.requiresAuth !== false
  const requiredRoles = to.meta.roles

  if (requiresAuth && !authStore.token) {
    // 需要登录但未登录，跳转到登录页
    next('/login')
  } else if (requiresAuth && requiredRoles && !requiredRoles.includes(authStore.user?.role)) {
    // 需要特定角色但没有权限
    alert('您没有权限访问此页面')
    next('/')
  } else if (to.path === '/login' && authStore.token) {
    // 已登录访问登录页，跳转到首页
    if (authStore.user?.role === 'admin') {
      next('/admin-dashboard')
    } else {
      next('/')
    }
  } else {
    next()
  }
})

export default router

