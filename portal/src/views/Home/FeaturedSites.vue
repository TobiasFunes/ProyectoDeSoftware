<template>
  <section class="featured-sites">
    <h2>Sitios Destacados</h2>
    <div v-if="loading" class="loading-message">Cargando sitios...</div>
    <div v-else class="sites-grid">
      <SitioCard 
        v-for="sitio in sitios" 
        :key="sitio.id" 
        :sitio="sitio"
      />
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import SitioCard from '@/components/Sitios/SitioCard.vue';
import api from '@/services/api';

const router = useRouter();
const sitios = ref([]);
const loading = ref(true);
const error = ref(null);

onMounted(async () => {
  try {
    const response = await api.getSitios({ 
      page: 1, 
      per_page: 6,
      orden: 'fecha',
      direccion: 'desc'
    });
    sitios.value = response.data.sitios;
  } catch (err) {
    console.error('Error al cargar sitios:', err);
    error.value = 'Error al cargar los sitios';
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
.featured-sites {
  padding: 2rem;
  background-color: #2c2c2c; /* Un poco más claro que el fondo del main */
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  margin-bottom: 2rem;
  color: var(--vt-c-text-dark-1); /* Texto claro para contraste */
}

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.featured-sites h2 {
  font-size: 2rem;
  color: var(--color-heading);
  margin: 0;
}

.ver-todos {
  color: var(--vt-c-indigo);
  font-weight: 600;
  text-decoration: none;
  transition: color 0.2s;
}

.ver-todos:hover {
  color: var(--vt-c-indigo-dark);
  text-decoration: underline;
}

.loading,
.error,
.empty {
  text-align: center;
  padding: 2rem;
  font-size: 1.1rem;
}

.error {
  color: #e74c3c;
}

.empty {
  color: #7f8c8d;
}

.sites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

@media (max-width: 768px) {
  .sites-grid {
    grid-template-columns: 1fr;
  }
  
  .header-section {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
}
</style>