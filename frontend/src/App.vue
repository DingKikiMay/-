<template>
  <div class="min-h-screen bg-gray-50">
    <Navbar v-if="isAuthenticated" />
    <main :class="isAuthenticated ? 'container mx-auto px-4 py-8' : ''">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from './components/Navbar.vue'
import { useAuthStore } from './stores/auth'

const route = useRoute()
const authStore = useAuthStore()

const isAuthenticated = computed(() => {
  return authStore.token && route.path !== '/login'
})
</script>

