<template>
  <div class="max-w-6xl mx-auto">
    <h2 class="text-2xl font-bold mb-6">管理员仪表板</h2>
    
    <div class="grid md:grid-cols-3 gap-6 mb-6">
      <div class="bg-white p-6 rounded-lg shadow-md">
        <h3 class="text-lg font-semibold mb-2">用户管理</h3>
        <p class="text-gray-600 mb-4">管理系统用户</p>
        <router-link
          to="/admin/users"
          class="text-primary-600 hover:text-primary-700 font-medium"
        >
          前往管理 →
        </router-link>
      </div>

      <div class="bg-white p-6 rounded-lg shadow-md">
        <h3 class="text-lg font-semibold mb-2">备料预测</h3>
        <p class="text-gray-600 mb-4">查看未来食材需求</p>
        <router-link
          to="/preparation"
          class="text-primary-600 hover:text-primary-700 font-medium"
        >
          查看预测 →
        </router-link>
      </div>

          <div class="bg-white p-6 rounded-lg shadow-md">
            <h3 class="text-lg font-semibold mb-2">菜品管理</h3>
            <p class="text-gray-600 mb-4">管理菜品信息</p>
            <router-link
              to="/dishes"
              class="text-primary-600 hover:text-primary-700 font-medium"
            >
              前往管理 →
            </router-link>
          </div>

          <div class="bg-white p-6 rounded-lg shadow-md">
            <h3 class="text-lg font-semibold mb-2">订单管理</h3>
            <p class="text-gray-600 mb-4">管理用户订单</p>
            <router-link
              to="/admin/orders"
              class="text-primary-600 hover:text-primary-700 font-medium"
            >
              前往管理 →
            </router-link>
          </div>
        </div>
      </div>
    </template>

<script setup>
</script>

