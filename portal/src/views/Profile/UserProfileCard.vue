<template>
  <div class="user-profile-card-wrapper">
    <div v-if="loading" class="loading-state">
      <p>Cargando perfil...</p>
    </div>

    <div v-else-if="user" class="user-profile-card">
      <div class="profile-header">
        <h3>Imagen</h3>
        <h2>{{ user.nombre }} {{ user.apellido }}</h2>
        <p>{{ user.email }}</p>
      </div>
    </div>

    <div v-else class="error-state">
      <p>No se pudo cargar la información del usuario. Por favor, inicia sesión.</p>
    </div>
  </div>
</template>

<script setup>
import api from '@/services/api.js'
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'

// Usar el store en lugar de estado local
const store = useStore()
const user = computed(() => store.state.auth.user)
const loading = ref(false)

onMounted(async () => {
  // --- TEST DE CONEXIÓN ---
  try {
    const testResponse = await api.testConnection();
  } catch (e) {
    console.error("❌ Falló la petición de prueba al backend:", e);
  }
  
  loading.value = false;
});
</script>

<style scoped>
.user-profile-card {
  background-color: var(--color-background-soft);
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  border: 1px solid var(--color-border);
}

.avatar {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  border: 3px solid var(--color-border-hover);
  margin-bottom: 1rem;
}

.profile-header h2 {
  margin: 0;
  font-size: 1.8rem;
  color: var(--color-heading);
}

.profile-header p {
  color: var(--color-text-mute);
  margin-bottom: 1.5rem;
}

.profile-bio {
  margin-bottom: 1.5rem;
}

.btn-edit {
  background-color: var(--vt-c-indigo);
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}
</style>