<template>
  <div class="max-w-4xl mx-auto">
    <div class="text-center mb-12">
      <h1 class="text-5xl font-bold text-gray-900 mb-4">
        校园食堂智慧预订与营养分析系统
      </h1>
      <p class="text-xl text-gray-600">
        便捷点餐 · 营养分析 · 智能备料
      </p>
    </div>

    <div class="grid md:grid-cols-3 gap-6 mb-12">
      <div class="bg-white p-6 rounded-lg shadow-md">
        <div class="text-4xl mb-4">🍽️</div>
        <h3 class="text-xl font-semibold mb-2">在线点餐</h3>
        <p class="text-gray-600 mb-4">
          浏览丰富菜品，轻松下单预订，支持午餐和晚餐选择
        </p>
        <router-link
          to="/dishes"
          class="text-primary-600 hover:text-primary-700 font-medium"
        >
          查看菜品 →
        </router-link>
      </div>

      <div class="bg-white p-6 rounded-lg shadow-md">
        <div class="text-4xl mb-4">📊</div>
        <h3 class="text-xl font-semibold mb-2">营养分析</h3>
        <p class="text-gray-600 mb-4">
          查看订单营养成分，了解NRV占比，科学饮食管理
        </p>
        <router-link
          to="/my-orders"
          class="text-primary-600 hover:text-primary-700 font-medium"
        >
          我的订单 →
        </router-link>
      </div>

      <div class="bg-white p-6 rounded-lg shadow-md">
        <div class="text-4xl mb-4">📦</div>
        <h3 class="text-xl font-semibold mb-2">备料预测</h3>
        <p class="text-gray-600 mb-4">
          智能预测未来食材需求，优化库存管理，减少浪费
        </p>
        <router-link
          to="/preparation"
          class="text-primary-600 hover:text-primary-700 font-medium"
        >
          查看预测 →
        </router-link>
      </div>
    </div>

    <div class="bg-white p-8 rounded-lg shadow-md">
      <h2 class="text-2xl font-bold mb-4">快速开始</h2>
      <ol class="list-decimal list-inside space-y-2 text-gray-700">
        <li>在"用户管理"中创建或选择用户</li>
        <li>在"菜品"页面浏览可用菜品</li>
        <li>在"下单"页面选择菜品和餐次，创建订单</li>
        <li>在"我的订单"中查看订单详情和营养分析</li>
      </ol>
    </div>
  </div>
</template>

<script setup>
</script>

