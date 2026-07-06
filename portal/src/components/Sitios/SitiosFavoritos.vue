<template>
  <section v-if="isLoggedIn" class="sitios-section">
    <header class="section-header">
      <h2>Mis Favoritos</h2>
      <router-link to="/profile" class="ver-mas-btn">
        Ver más
      </router-link>
    </header>

    <div v-if="loading" class="feedback-message">Cargando tus favoritos...</div>
    <div v-else-if="error" class="feedback-message error">{{ error }}</div>
    
    <div v-else-if="favoritos.length > 0" class="sitios-grid">
      <SitioCard v-for="sitio in favoritos" :key="sitio.id" :sitio="sitio" />
    </div>

    <div v-else class="feedback-message">
      <p>Aún no has guardado sitios como favoritos.</p>
      <p class="sub-message">¡Explora y guarda los que más te gusten!</p>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { useStore } from 'vuex';
import api from '@/services/api';
import SitioCard from '@/components/Sitios/SitioCard.vue';

const store = useStore();
const favoritos = ref([]);
const loading = ref(true);
const error = ref(null);

const isLoggedIn = computed(() => store.getters['auth/isLoggedIn']);
const user = computed(() => store.state.auth.user);

const cargarFavoritos = async () => {
  if (!user.value?.email) return;

  loading.value = true;
  error.value = null;

  try {
    const userEmail = user.value.email;
    const response = await api.get_user_favorites(userEmail);
    favoritos.value = (response.data?.favoritos || []).slice(0, 4);

  } catch (err) {
    console.error("Error al cargar los sitios favoritos:", err);
    error.value = "No se pudieron cargar tus favoritos.";
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  if (isLoggedIn.value && user.value) {
    cargarFavoritos();
  } else {
    loading.value = false;
  }
});

watch(user, (nuevoUsuario) => {
  if (nuevoUsuario && nuevoUsuario.email) {
    cargarFavoritos();
  }
});
</script>

<style scoped>
/* Reutilizamos los mismos estilos que las otras secciones para consistencia */
.sitios-section { margin-bottom: 3rem; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.section-header h2 { font-size: 1.8rem; font-weight: 700; }
.ver-mas-btn { text-decoration: none; color: var(--vt-c-indigo); font-weight: 600; }
.sitios-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1.5rem; }
.feedback-message { text-align: center; padding: 2rem; color: #6b7280; }
.feedback-message.error { color: #ef4444; }
.sub-message { font-size: 0.9rem; color: #9ca3af; margin-top: 0.5rem; }
</style>

