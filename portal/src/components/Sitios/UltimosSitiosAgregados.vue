<template>
  <section class="sitios-section">
    <header class="section-header">
      <h2>Últimos Sitios Agregados</h2>
      <router-link to="/sitios?orden=fecha&direccion=desc" class="ver-mas-btn">
        Ver más
      </router-link>
    </header>

    <div v-if="loading" class="feedback-message">Cargando sitios...</div>
    <div v-else-if="error" class="feedback-message error">{{ error }}</div>
    
    <div v-else-if="sitios.length > 0" class="sitios-grid">
      <SitioCard v-for="sitio in sitios" :key="sitio.id" :sitio="sitio" />
    </div>

    <div v-else class="feedback-message">No hay sitios agregados por el momento.</div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import SitioCard from '@/components/Sitios/SitioCard.vue';

const sitios = ref([]);
const loading = ref(true);
const error = ref(null);

onMounted(async () => {
  try {
    const params = {
      orden: 'fecha',
      direccion: 'desc',
      per_page: 4
    };
    const response = await api.getSitios(params);
    sitios.value = response.data.sitios;
  } catch (err) {
    console.error("Error al cargar los últimos sitios agregados:", err);
    error.value = "No se pudieron cargar los sitios.";
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
/* Reutilizamos los mismos estilos que las otras secciones para consistencia */
.sitios-section {
  margin-bottom: 3rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-header h2 {
  font-size: 1.8rem;
  font-weight: 700;
}

.ver-mas-btn {
  text-decoration: none;
  color: var(--vt-c-indigo);
  font-weight: 600;
}

.sitios-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
}

.feedback-message {
  text-align: center;
  padding: 2rem;
  color: #6b7280;
}
.feedback-message.error {
  color: #ef4444;
}
</style>

