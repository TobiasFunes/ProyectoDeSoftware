<template>
  <div class="sitios-view">
    <div class="container">
      <header class="page-header">
        <h1>Sitios Históricos</h1>
        <p class="subtitle">Descubre el patrimonio histórico y cultural</p>
      </header>

      <!-- Barra de búsqueda -->
      <div class="search-bar">
        <input 
          v-model="searchQuery" 
          @input="onSearchInput"
          type="text" 
          placeholder="Buscar por nombre o descripción..."
          class="search-input"
        />
        <button @click="buscar" class="btn-search">
          🔍 Buscar
        </button>
      </div>

      <!-- Filtros -->
      <div class="filters-section">
        <button @click="toggleFilters" class="btn-toggle-filters">
          {{ showFilters ? '▲' : '▼' }} Filtros {{ filtrosActivos > 0 ? `(${filtrosActivos})` : '' }}
        </button>
        
        <transition name="slide">
          <div v-show="showFilters" class="filters-panel">
            <div class="filter-grid">
              <!-- Provincia -->
              <div class="filter-item">
                <label>Provincia</label>
                <select v-model="filtros.provincia" @change="aplicarFiltros">
                  <option value="">Todas</option>
                  <option v-for="prov in opcionesFiltros.provincias" :key="prov" :value="prov">
                    {{ prov }}
                  </option>
                </select>
              </div>

              <!-- Ciudad (texto libre) -->
              <div class="filter-item">
                <label>Ciudad</label>
                <input 
                  v-model="filtros.ciudad" 
                  @input="onCiudadInput"
                  type="text" 
                  placeholder="Ej: La Plata"
                  class="filter-input"
                />
              </div>

              <!-- Estado -->
              <div class="filter-item">
                <label>Estado de Conservación</label>
                <select v-model="filtros.estado" @change="aplicarFiltros">
                  <option value="">Todos</option>
                  <option v-for="estado in opcionesFiltros.estados" :key="estado.value" :value="estado.value">
                    {{ estado.label }}
                  </option>
                </select>
              </div>

              <!-- Tags -->
              <div class="filter-item filter-tags">
                <label>Tags</label>
                <div class="tags-checkboxes">
                  <label v-for="tag in opcionesFiltros.tags" :key="tag.id" class="checkbox-label">
                    <input 
                      type="checkbox" 
                      :value="tag.id" 
                      v-model="filtros.tags"
                      @change="aplicarFiltros"
                    />
                    <span>{{ tag.nombre }}</span>
                  </label>
                </div>
              </div>

              <!-- Filtros de favoritos -->
              <div class="filter-item filter-favourites" v-if="isLoggedIn">
                <label class="checkbox-container">
                  <input 
                      type="checkbox" 
                      v-model="filtros.soloFavoritos" 
                      @change="aplicarFiltros"
                  />
                  <span class="checkmark"></span>
                  Solo favoritos
                </label>
              </div>
              
            </div>

            <!-- Mapa dentro del panel de filtros -->
            <div class="map-container-section">
              <button @click="toggleMapa" class="btn-toggle-map-filter">
                {{ showMapa ? '🗺️ Ocultar mapa' : '🗺️ Ver mapa' }}
              </button>
              
              <transition name="slide">
                <div v-show="showMapa" class="map-wrapper-filter">
                  <MiMapa 
                    :sitios="sitiosMapa"
                    :resetMap="resetMapTrigger"
                    @area-actualizada="manejarAreaActualizada"
                  />
                </div>
              </transition>
            </div>

            <!-- Botón limpiar -->
            <div class="filter-actions">
              <button @click="limpiarFiltros" class="btn-clear">
                🗑️ Limpiar filtros
              </button>
            </div>
          </div>
        </transition>
      </div>

      <!-- Ordenamiento -->
      <div class="sort-section">
        <div class="sort-info">
          <span v-if="loading">Cargando...</span>
          <span v-else>{{ total }} sitios encontrados</span>
        </div>
        <div class="sort-controls">
          <select v-model="ordenamiento.campo" @change="aplicarOrdenamiento" class="sort-select">
            <option value="fecha">Fecha de registro</option>
            <option value="nombre">Nombre</option>
            <option value="ranking">Mejor rankeados</option>
          </select>
          <button @click="toggleDireccion" class="btn-direction" :title="ordenamiento.direccion === 'asc' ? 'Ascendente' : 'Descendente'">
            {{ ordenamiento.direccion === 'asc' ? '↑' : '↓' }}
          </button>
        </div>
      </div>

      <!-- Grid de sitios -->
      <div v-if="loading" class="loading-state">
        <p>⏳ Cargando sitios...</p>
      </div>

      <div v-else-if="error" class="error-state">
        <p>❌ {{ error }}</p>
        <button @click="cargarSitios" class="btn-retry">Reintentar</button>
      </div>

      <div v-else-if="sitios.length === 0" class="empty-state">
        <p>No se encontraron sitios con los criterios seleccionados</p>
      </div>

      <div v-else class="sitios-grid">
        <SitioCard 
          v-for="sitio in sitios" 
          :key="sitio.id" 
          :sitio="sitio"
        />
      </div>

      <!-- Paginación -->
      <div v-if="!loading && sitios.length > 0 /*&& !areaMapa*/" class="pagination">
        <button 
          @click="cambiarPagina(paginaActual - 1)" 
          :disabled="!hasPrev"
          class="btn-page"
        >
          ← Anterior
        </button>
        
        <div class="page-numbers">
          <span class="page-info">
            Página {{ paginaActual }} de {{ totalPaginas }}
          </span>
        </div>
        
        <button 
          @click="cambiarPagina(paginaActual + 1)" 
          :disabled="!hasNext"
          class="btn-page"
        >
          Siguiente →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useStore } from 'vuex';
import SitioCard from '@/components/shared/SitioCard.vue';
import api from '@/services/api';
import MiMapa from '@/views/MapView.vue';

const areaMapa = ref(null);
const router = useRouter();
const route = useRoute();
const store = useStore();

const isLoggedIn = computed(() => store.getters['auth/isLoggedIn']);

// Estado
const sitios = ref([]); 
const sitiosMapa = ref([]); 
const allSitiosGeo = ref([]); 

const loading = ref(true);
const error = ref(null);
const showFilters = ref(false);
const showMapa = ref(false);
const resetMapTrigger = ref(false);

// Búsqueda y Filtros
const searchQuery = ref('');
const filtros = ref({ provincia: '', ciudad: '', estado: '', tags: [] });
const opcionesFiltros = ref({ provincias: [], tags: [], estados: [] });

// Ordenamiento
const ordenamiento = ref({ campo: 'fecha', direccion: 'desc' });

// Paginación
const paginaActual = ref(1);
const totalPaginas = ref(1);
const total = ref(0);
const hasNext = ref(false);
const hasPrev = ref(false);
const ITEMS_PER_PAGE = 9; 

// Computed
const filtrosActivos = computed(() => {
  let count = 0;
  if (filtros.value.provincia) count++;
  if (filtros.value.ciudad) count++;
  if (filtros.value.estado) count++;
  if (filtros.value.tags.length > 0) count++;
  return count;
});

// Métodos

const cargarSitios = async () => {
  loading.value = true;
  error.value = null;
  
  try {
    if (areaMapa.value) {
      
      if (allSitiosGeo.value.length === 0) {
          const response = await api.getSitiosByLocation({
            latitud: areaMapa.value.latitud,
            longitud: areaMapa.value.longitud,
            radio: areaMapa.value.radio
          });
          
          let filtrados = response.data.sitios;
          
          if (searchQuery.value) {
            const query = searchQuery.value.toLowerCase();
            filtrados = filtrados.filter(s => 
              s.nombre_sitio?.toLowerCase().includes(query) || 
              s.descripcion_breve?.toLowerCase().includes(query)
            );
          }
          if (filtros.value.provincia) filtrados = filtrados.filter(s => s.provincia === filtros.value.provincia);
          if (filtros.value.ciudad) filtrados = filtrados.filter(s => s.ciudad?.toLowerCase().includes(filtros.value.ciudad.toLowerCase()));
          if (filtros.value.estado) filtrados = filtrados.filter(s => s.estado_conservacion === filtros.value.estado);
          if (filtros.value.tags.length > 0) filtrados = filtrados.filter(s => s.tags?.some(t => filtros.value.tags.includes(t.id)));

          allSitiosGeo.value = filtrados;
          sitiosMapa.value = filtrados; 
      }

      let sitiosOrdenados = [...allSitiosGeo.value];
      
      const campo = ordenamiento.value.campo;
      const direccion = ordenamiento.value.direccion === 'asc' ? 1 : -1;
      
      console.log(`Ordenando por: ${campo}, Dirección: ${direccion} (${ordenamiento.value.direccion})`);

      sitiosOrdenados.sort((a, b) => {
          let valA, valB;
          
          if (campo === 'nombre') {
            valA = a.nombre_sitio?.toLowerCase() || '';
            valB = b.nombre_sitio?.toLowerCase() || '';
          } else if (campo === 'ranking') {
            
            valA = parseFloat(a.promedio_valoracion ?? a.valoracion ?? a.rating ?? 0);
            valB = parseFloat(b.promedio_valoracion ?? b.valoracion ?? b.rating ?? 0);
          } else { 

            valA = new Date(a.created_at || a.fecha_creacion || 0).getTime();
            valB = new Date(b.created_at || b.fecha_creacion || 0).getTime();
          }

         

          if (valA < valB) return -1 * direccion;
          if (valA > valB) return 1 * direccion;
          return 0;
      });
      
      if (sitiosOrdenados.length > 0) {
         console.log("Primer elemento tras ordenar:", sitiosOrdenados[0].nombre_sitio, sitiosOrdenados[0].promedio_valoracion);
      }

      // 3. Paginación
      total.value = sitiosOrdenados.length;
      totalPaginas.value = Math.ceil(total.value / ITEMS_PER_PAGE);

      const start = (paginaActual.value - 1) * ITEMS_PER_PAGE;
      const end = start + ITEMS_PER_PAGE;
      sitios.value = sitiosOrdenados.slice(start, end);

      hasNext.value = paginaActual.value < totalPaginas.value;
      hasPrev.value = paginaActual.value > 1;
      
    } else {
      const params = {
        page: paginaActual.value,
        per_page: ITEMS_PER_PAGE,
        orden: ordenamiento.value.campo,
        direccion: ordenamiento.value.direccion,
      };
      if (searchQuery.value) params.texto = searchQuery.value;
      if (filtros.value.provincia) params.provincia = filtros.value.provincia;
      if (filtros.value.ciudad) params.ciudad = filtros.value.ciudad;
      if (filtros.value.estado) params.estado = filtros.value.estado;
      if (filtros.value.estado) params.estado = filtros.value.estado;
      if (filtros.value.tags.length > 0) params.tags = filtros.value.tags.join(',');
      if (filtros.value.soloFavoritos) params.solo_favoritos = 'true';

      const response = await api.getSitios(params);
      const data = response.data;
      
      sitios.value = data.sitios; 
      totalPaginas.value = data.pages;
      total.value = data.total;
      hasNext.value = data.has_next;
      hasPrev.value = data.has_prev;

      const paramsMapa = { ...params };
      paramsMapa.page = 1;
      paramsMapa.per_page = 1000; 
      
      api.getSitios(paramsMapa).then(res => {
        sitiosMapa.value = res.data.sitios; 
      }).catch(e => console.error("Error cargando marcadores mapa", e));
    }
    
  } catch (err) {
    console.error('Error al cargar sitios:', err);
    error.value = 'Error al cargar los sitios.';
  } finally {
    loading.value = false;
  }
};

const cargarOpcionesFiltros = async () => {
  try {
    const response = await api.getFiltros();
    opcionesFiltros.value = response.data;
  } catch (err) {
    console.error('Error filtros:', err);
  }
};

// Acciones
const buscar = () => {
  paginaActual.value = 1;
  allSitiosGeo.value = []; 
  actualizarURL();
  cargarSitios();
};

const aplicarFiltros = () => {
  paginaActual.value = 1;
  allSitiosGeo.value = []; 
  actualizarURL();
  cargarSitios();
};

const actualizarURL = () => {
  const query = {};
  if (searchQuery.value) query.texto = searchQuery.value;
  if (filtros.value.provincia) query.provincia = filtros.value.provincia;
  if (filtros.value.ciudad) query.ciudad = filtros.value.ciudad;
  if (filtros.value.estado) query.estado = filtros.value.estado;
  if (filtros.value.tags.length > 0) query.tags = filtros.value.tags.join(',');
  if (filtros.value.soloFavoritos) query.soloFavoritos = 'true';
  if (ordenamiento.value.campo !== 'fecha') query.orden = ordenamiento.value.campo;
  if (ordenamiento.value.direccion !== 'desc') query.direccion = ordenamiento.value.direccion;
  if (paginaActual.value > 1) query.page = paginaActual.value;
  
  if (areaMapa.value) {
    query.lat = areaMapa.value.latitud.toFixed(6);
    query.lon = areaMapa.value.longitud.toFixed(6);
    query.rad = areaMapa.value.radio;
  }
  router.push({ path: '/sitios', query });
};

const limpiarFiltros = () => {
  searchQuery.value = '';
  filtros.value = { provincia: '', ciudad: '', estado: '', tags: [], soloFavoritos: false };
  ordenamiento.value = { campo: 'fecha', direccion: 'desc' };
  paginaActual.value = 1;
  areaMapa.value = null;
  allSitiosGeo.value = []; 
  sitiosMapa.value = []; 
  
  resetMapTrigger.value = true;
  setTimeout(() => resetMapTrigger.value = false, 100);

  router.push({ path: '/sitios' });
};

const manejarAreaActualizada = (nuevaArea) => {
  paginaActual.value = 1;
  areaMapa.value = nuevaArea;
  allSitiosGeo.value = []; 
  actualizarURL();
  cargarSitios();
};


const toggleFilters = () => showFilters.value = !showFilters.value;
const toggleMapa = () => showMapa.value = !showMapa.value;

// Ordenamiento y Paginación
const aplicarOrdenamiento = () => {
  paginaActual.value = 1;
  actualizarURL();
  cargarSitios();
};

const toggleDireccion = () => {
  ordenamiento.value.direccion = ordenamiento.value.direccion === 'asc' ? 'desc' : 'asc';
  aplicarOrdenamiento();
};

const cambiarPagina = (nuevaPagina) => {
  if (nuevaPagina >= 1 && nuevaPagina <= totalPaginas.value) {
    paginaActual.value = nuevaPagina;
    actualizarURL();
    cargarSitios(); 
  }
};

// Lifecycle y Watch
onMounted(() => {
  if (route.query.texto) searchQuery.value = route.query.texto;
  if (route.query.provincia) filtros.value.provincia = route.query.provincia;
  if (route.query.ciudad) filtros.value.ciudad = route.query.ciudad;
  if (route.query.estado) filtros.value.estado = route.query.estado;
  if (route.query.tags) filtros.value.tags = route.query.tags.split(',').map(id => parseInt(id));
  if (route.query.soloFavoritos) filtros.value.soloFavoritos = route.query.soloFavoritos === 'true';
  if (route.query.orden) ordenamiento.value.campo = route.query.orden;
  if (route.query.direccion) ordenamiento.value.direccion = route.query.direccion;
  if (route.query.page) paginaActual.value = parseInt(route.query.page);
  
  if (route.query.lat && route.query.lon && route.query.rad) {
    areaMapa.value = {
      latitud: parseFloat(route.query.lat),
      longitud: parseFloat(route.query.lon),
      radio: parseInt(route.query.rad)
    };
  }
  
  cargarOpcionesFiltros();
  cargarSitios();
});

watch(() => route.query, (newQuery) => {
  const lat = parseFloat(newQuery.lat);
  if (!lat) {
    areaMapa.value = null;
    allSitiosGeo.value = [];
  }
  cargarSitios();
}, { deep: true });
</script>

<style scoped>
.sitios-view {
  min-height: 100vh;
  padding: 2rem 0;
  background-color: var(--color-background);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1rem;
}

/* Header */
.page-header {
  text-align: center;
  margin-bottom: 2rem;
}

.page-header h1 {
  font-size: 2.5rem;
  color: var(--color-heading);
  margin-bottom: 0.5rem;
}

.subtitle {
  color: #7f8c8d;
  font-size: 1.1rem;
}

/* Búsqueda */
.search-bar {
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.search-input {
  flex: 1;
  padding: 0.75rem 1rem;
  border: 2px solid var(--color-border);
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.2s;
}

.search-input:focus {
  outline: none;
  border-color: var(--vt-c-indigo);
}

.btn-search {
  padding: 0.75rem 1.5rem;
  background-color: var(--vt-c-indigo);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-search:hover {
  background-color: var(--vt-c-indigo-dark);
}

/* Filtros */
.filters-section {
  margin-bottom: 1.5rem;
}

.btn-toggle-filters {
  width: 100%;
  padding: 0.75rem;
  background-color: #2c3e50;
  color: white;
  border: 2px solid #3498db;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-toggle-filters:hover {
  background-color: #34495e;
}

.filters-panel {
  margin-top: 1rem;
  padding: 1.5rem;
  background-color: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.filter-item label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: var(--color-heading);
}

.filter-item select,
.filter-input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid var(--color-border);
  border-radius: 6px;
  background-color: white;
}

.filter-tags {
  grid-column: 1 / -1;
}

.tags-checkboxes {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.filter-actions {
  display: flex;
  justify-content: flex-end;
}

.btn-clear {
  padding: 0.5rem 1rem;
  background-color: #e74c3c;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  margin-top: 1%;
}

.btn-clear:hover {
  background-color: #c0392b;
}

/* Mapa dentro de filtros */
.map-container-section {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 2px solid var(--color-border);
}

.btn-toggle-map-filter {
  width: 100%;
  padding: 0.75rem;
  background-color: var(--vt-c-indigo);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
  margin-bottom: 1rem;
}

.btn-toggle-map-filter:hover {
  background-color: var(--vt-c-indigo-dark);
}

.map-wrapper-filter {
  width: 100%;
  height: 600px;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid var(--color-border);
  background-color: white;
}

/* Ordenamiento */
.sort-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding: 1rem;
  background-color: var(--color-background-soft);
  border-radius: 8px;
}

.sort-info {
  font-weight: 600;
  color: var(--color-heading);
}

.sort-controls {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.btn-toggle-map {
  padding: 0.5rem 1rem;
  background-color: var(--vt-c-indigo);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-toggle-map:hover {
  background-color: var(--vt-c-indigo-dark);
}

.sort-select {
  padding: 0.5rem;
  border: 1px solid var(--color-border);
  border-radius: 6px;
}

.btn-direction {
  padding: 0.5rem 1rem;
  background-color: white;
  border: 1px solid var(--color-border);
  border-radius: 6px;
  cursor: pointer;
  font-size: 1.2rem;
}

.btn-direction:hover {
  background-color: var(--color-border);
}

/* Mapa */
.map-wrapper {
  width: 100%;
  height: 500px;
  margin-top: 1.5rem;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid var(--color-border);
}

/* Estados */
.loading-state,
.error-state,
.empty-state {
  text-align: center;
  padding: 3rem 1rem;
  font-size: 1.1rem;
}

.error-state {
  color: #e74c3c;
}

.btn-retry {
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  background-color: var(--vt-c-indigo);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

/* Grid */
.sitios-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

/* Paginación */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  padding: 2rem 0;
}

.btn-page {
  padding: 0.75rem 1.5rem;
  background-color: var(--vt-c-indigo);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-page:hover:not(:disabled) {
  background-color: var(--vt-c-indigo-dark);
}

.btn-page:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.page-info {
  font-weight: 600;
  color: var(--color-heading);
}

/* Animaciones */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive */
@media (max-width: 768px) {
  .page-header h1 {
    font-size: 2rem;
  }
  
  .search-bar {
    flex-direction: column;
  }
  
  .filter-grid {
    grid-template-columns: 1fr;
  }
  
  .sort-section {
    flex-direction: column;
    gap: 1rem;
  }
  
  .sitios-grid {
    grid-template-columns: 1fr;
  }
  
  .pagination {
    flex-direction: column;
  }
}
</style>
