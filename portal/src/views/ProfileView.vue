<script setup>
import { ref, computed, onMounted } from 'vue';
import { useStore } from 'vuex';
import UserProfileCard from './Profile/UserProfileCard.vue';
import TabNavigation from './Profile/TabNavigation.vue';
import UserReviewsList from './Profile/UserReviewsList.vue';
import UserFavoritesList from './Profile/UserFavoritesList.vue';

const store = useStore();
const activeTab = ref('reviews'); // 'reviews' o 'favorites'

const user = computed(() => store.state.auth.user);
const isLoggedIn = computed(() => store.state.auth.isLoggedIn);

onMounted(async () => {
  // Verificar si hay token en localStorage
  const token = localStorage.getItem('access_token');
  
  if (!token && isLoggedIn.value) {
    // Estado inconsistente: loggeado pero sin token
    store.commit('auth/logoutUserState');
    return;
  }
  
  // Si está loggeado pero no tenemos datos del usuario, intentar obtenerlos
  if (isLoggedIn.value && token && (!user.value || Object.keys(user.value).length === 0)) {
    try {
      await store.dispatch('auth/fetchUser');
    } catch (error) {
      console.error('❌ Error al obtener datos del usuario:', error);
      await store.dispatch('auth/logoutUser');
    }
  }
  
  // Si no está loggeado y no hay token, redirigir al home
  if (!isLoggedIn.value && !token) {
    window.location.href = '/';
  }
});

function selectTab(tab) {
  activeTab.value = tab;
}
</script>

<template>
  <div class="profile-view">
    <div class="profile-sidebar">
      <UserProfileCard />
    </div>
    <div class="profile-content">
      <TabNavigation :active-tab="activeTab" @select-tab="selectTab" />
      <div class="tab-content">
        <UserReviewsList v-if="activeTab === 'reviews'" />
        <UserFavoritesList v-if="activeTab === 'favorites'" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.profile-view {
  display: grid;
  grid-template-columns: 1fr; /* Mobile first: una sola columna */
  gap: 2rem;
}

@media (min-width: 768px) {
  .profile-view {
    grid-template-columns: 320px 1fr; /* Sidebar a la izquierda en desktop */
  }
}
</style>
