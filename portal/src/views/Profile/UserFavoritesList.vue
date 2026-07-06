<template>
  <div class="favorites-list">
    <div class="list-controls">
      <select v-model="currentSort" @change="sortFavorites">
        <option value="desc">Agregados más recientes</option>
        <option value="asc">Agregados más antiguos</option>
      </select>
    </div>

    <div v-if="favorites.length > 0" class="items-container">
      <FavoriteSiteItem v-for="site in paginatedFavoritos" :key="site.id" :site="site" />
      
      <div v-if="totalPages > 1" class="pagination-container">
        <PaginationControls 
          :current-page="currentPage" 
          :total-pages="totalPages" 
          @page-changed="handlePageChange" 
        />
      </div>
    </div>

    <EmptyState v-else message="Aún no marcaste ningún sitio como favorito." />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import FavoriteSiteItem from './FavoriteSiteItem.vue';
import PaginationControls from '@/components/shared/PaginationControls.vue';
import EmptyState from '@/components/shared/EmptyState.vue';
import api from '../../services/api'; // Ajusta la ruta según tu estructura
import { useStore } from 'vuex'

const store = useStore()
const user = computed(() => store.state.auth.user)
const favsPorPagina = 25;

const favorites = ref([]);
const loading = ref(true);
const error = ref(null);
const currentPage = ref(1);
const currentSort = ref('desc'); // Valor por defecto

// Propiedades computadas
const totalFavoritos = computed(() => favorites.value.length);
const totalPages = computed(() => Math.ceil(totalFavoritos.value / favsPorPagina));

const paginatedFavoritos = computed(() => {
  const start = (currentPage.value - 1) * favsPorPagina;
  const end = start + favsPorPagina;
  return favorites.value.slice(start, end);
});

// --- LÓGICA DE ORDENAMIENTO ---
function sortFavorites() {
  // Creamos una copia para ordenar, aunque en Vue 3 refs se pueden mutar directamente, 
  // sort muta el array original 'in-place'.
  favorites.value.sort((a, b) => {
    // Intentamos usar fecha_de_registro si existe, sino usamos ID (que suele ser secuencial)
    let valA = a.fecha_de_registro ? new Date(a.fecha_de_registro).getTime() : a.id;
    let valB = b.fecha_de_registro ? new Date(b.fecha_de_registro).getTime() : b.id;

    if (currentSort.value === 'asc') {
      return valA - valB; // Menor a Mayor (Antiguos primero)
    } else {
      return valB - valA; // Mayor a Menor (Recientes primero)
    }
  });
  
  // Opcional: Volver a la página 1 al reordenar para no perder al usuario
  currentPage.value = 1;
}

function handlePageChange(page) {
  currentPage.value = page;
}

onMounted(async () => {
  loading.value = true;
  try {
    const userEmail = user.value?.email;
    if (!userEmail) {
      error.value = 'Usuario no autenticado.';
      return;
    }
    
    const resp = await api.get_user_favorites(userEmail);
    favorites.value = resp?.data?.favoritos || [];
    
    // Aplicar el orden por defecto una vez cargados los datos
    sortFavorites();
    
  } catch (e) {
    console.error('Error cargando favoritos de usuario', e);
    error.value = 'Error cargando favoritos.';
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
.list-controls {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 1rem;
}

select {
  padding: 0.5rem;
  border-radius: 4px;
  border: 1px solid var(--color-border);
  background-color: var(--color-background);
  color: var(--color-text);
  cursor: pointer;
}
</style>