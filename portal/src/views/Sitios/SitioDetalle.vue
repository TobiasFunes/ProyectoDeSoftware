<template>
  <div class="sitio-detalle-container">
    <div class="header-actions">
      <button @click="goBack" class="btn-volver">← Volver al listado</button>
    </div>

    <!-- Estado de Carga -->
    <Toast ref="toast" />

    <div v-if="isLoading" class="loading-message">
      <p>Cargando detalles del sitio...</p>
    </div>

    <!-- Estado de Error -->
    <div v-else-if="error" class="error-message">
      <h2>Algo salió mal.</h2>
      <p>{{ error }}</p>
      <router-link to="/" class="button">Volver al inicio</router-link>
    </div>

    <!-- Estado sin datos/error inesperado -->
    <div v-else-if="!sitio && !error && !isLoading" class="no-data-message">
      <p>No se pudo cargar la información del sitio. Intente de nuevo más tarde.</p>
    </div>

    <!-- Contenido del Sitio -->
    <div v-else-if="sitio" class="sitio-content">
      <header class="sitio-header">
        <div class="header-main">
          <h1 class="sitio-nombre">{{ sitio.nombre_sitio }}</h1>
          <button 
            @click="toggleFavorite" 

            :class="['favorite-btn', { 'is-favorite': isFavorite }]"
            :title="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
            :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'">
            <span class="heart-icon">{{ isFavorite ? '♥' : '♡' }}</span>
          </button>
        </div>
        <p class="sitio-ubicacion">{{ sitio.ciudad }}, {{ sitio.provincia }}</p>
        <div class="estado-container">
          <span :class="['chip-estado', getEstadoClass(sitio.estado_conservacion)]">
            {{ sitio.estado_conservacion }}
          </span>
        </div>
        <!-- Calificación Promedio -->
        <div v-if="statsResenas.totalResenas > 0" class="calificacion-promedio-container">
          <span class="estrellas">★★★★★</span>
          <span>{{ statsResenas.calificacionPromedio.toFixed(1) }} ({{ statsResenas.totalResenas }} reseñas)</span>
        </div>
      </header>

      <!-- Imagen de Portada y Galería -->
      <div v-if="(coverImage || galleryImages.length > 0)" class="media-section">
        <!-- Imagen de Portada -->
        <div v-if="coverImage" class="portada-container">
          <img :src="coverImage.url" :alt="'Portada de ' + sitio.nombre_sitio" class="portada-img">
        </div>

        <!-- Galería de Imágenes Adicionales -->
        <div v-if="galleryImages.length > 0" class="galeria-container">
          <h2 class="galeria-titulo">Galería</h2>
          <div class="galeria-grid">
            <img v-for="(imagen, index) in galleryImages" :key="imagen.id" :src="imagen.url" :alt="imagen.descripcion || `Imagen ${index + 1} de la galería de ${sitio.nombre_sitio}`" class="galeria-img">
          </div>
        </div>
      </div>

       <!-- Descripciones -->
      <section v-if="sitio.descripcion_breve || sitio.descripcion_completa" class="descripcion-section">
        <h2 class="section-title">Descripción</h2>
        <p class="descripcion-breve">{{ sitio.descripcion_breve }}</p>
        
        <div v-if="isDescripcionCompletaVisible" id="descripcion-completa-contenido" class="descripcion-completa">
          <p>{{ sitio.descripcion_completa }}</p>
        </div>

        <button v-if="sitio.descripcion_completa" 
                @click="toggleDescripcion" 
                class="toggle-descripcion-btn"
                aria-controls="descripcion-completa-contenido"
                :aria-expanded="isDescripcionCompletaVisible.toString()">
          {{ isDescripcionCompletaVisible ? 'Ver menos' : 'Ver más' }}
        </button>
      </section>

      <!-- Tags -->
      <section v-if="sitio.tags && sitio.tags.length > 0" class="tags-section">
        <h2 class="section-title">Tags</h2>
        <div class="tags-container">
          <RouterLink v-for="tag in sitio.tags" :key="tag.id" :to="`/sitios?tags=${tag.id}`" class="tag-chip">
            #{{ tag.nombre }}
          </RouterLink>
        </div>
      </section>

      <!-- Mapa -->
      <section v-if="sitio.latitud && sitio.longitud" class="map-section">
        <h2 class="section-title">Ubicación</h2>
        <SiteMap 
          :lat="sitio.latitud" 
          :lon="sitio.longitud"
          :siteName="sitio.nombre_sitio"
          :siteDescription="sitio.descripcion_breve"
        />
      </section>

      <!-- Reseñas del Sitio -->
      <ReseñaView :sitio-id="sitio.id" @stats-updated="actualizarStatsResenas" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useStore } from 'vuex';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import api from '@/services/api';
import SiteMap from '@/components/Sitios/SiteMap.vue';
import ReseñaView from '@/views/Reseñas/ReseñaView.vue';
import Toast from '@/components/shared/Toast.vue';

const router = useRouter();
const route = useRoute();
const store = useStore();
const user = computed(() => store.state.auth.user);

const toast = ref(null);
const sitio = ref(null);
const isLoading = ref(true);
const error = ref(null);
const isDescripcionCompletaVisible = ref(false);

// Estadísticas de las reseñas, actualizadas por el componente hijo.
const statsResenas = ref({
  totalResenas: 0,
  calificacionPromedio: 0
});

const isFavorite = computed(() => {
  return sitio.value ? sitio.value.is_favorited : false;
});

const coverImage = computed(() => {
  if (!sitio.value?.imagenes?.length) return null;
  return sitio.value.imagen_portada || null;
});

const galleryImages = computed(() => {
  if (!sitio.value?.imagenes?.length) return [];
  const cover = coverImage.value;
  if (!cover) return sitio.value.imagenes;
  return sitio.value.imagenes.filter(img => img.id !== cover.id);
});

onMounted(async () => {
  const sitioId = route.params.id;
  if (!sitioId) {
    error.value = "No se ha especificado un ID de sitio.";
    isLoading.value = false;
    return;
  }

  try {
    console.log(`Iniciando llamada a la API para el sitio ID: ${sitioId}`);
    
    const response = await api.getSitioById(sitioId);
    console.log("Respuesta recibida de la API:", response);

    if (response.data && typeof response.data === 'object') {
      sitio.value = response.data;
    } else {
      console.error("Error: La respuesta de la API no es un objeto válido.", response.data);
      error.value = "La respuesta del servidor no es válida.";
    }
  } catch (err) {
    if (err.response?.status === 404) {
      error.value = "El sitio histórico que buscas no fue encontrado o no está disponible.";
    } else {
      error.value = "No se pudieron cargar los datos del sitio. Por favor, intenta de nuevo más tarde.";
    }
    console.error("Error al cargar el sitio:", err);
  } finally {
    isLoading.value = false;
  }
});

const toggleDescripcion = () => {
  isDescripcionCompletaVisible.value = !isDescripcionCompletaVisible.value;
};

const actualizarStatsResenas = (stats) => {
  statsResenas.value = stats;
};

const goBack = () => {
  router.back();
};

const toggleFavorite = async () => {
  const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar'; 
  if (!store.getters['auth/isLoggedIn']) {
    toast.value.show('Debes iniciar sesión para agregar a favoritos', 'error');
    const loginUrl = `${API_BASE_URL}/auth/google/login`;
    window.location.href = loginUrl;
    return;
  }


  if (!sitio.value) return;

  const userEmail = user.value?.email;
  if (!userEmail) {
    toast.value.show('No se encontró el email del usuario en el estado.', 'error');
    return;
  }
  try {
    const response = await api.set_favorite(sitio.value.id, userEmail);
    // Actualizar el estado localmente para una respuesta visual inmediata
    sitio.value.is_favorited = response.data.is_favorited;
    const message = response.data.is_favorited
      ? 'Añadido a favoritos'
      : 'Eliminado de favoritos';
    toast.value.show(message, 'success');
  } catch (err) {
    console.error('Error al cambiar el estado de favorito:', err);
    toast.value.show('No se pudo actualizar el estado de favorito.', 'error');
  }
};

const getEstadoClass = (estado) => {
  switch (estado) {
    case 'Bueno':
      return 'estado-bueno';
    case 'Regular':
      return 'estado-regular';
    case 'Malo':
      return 'estado-malo';
    default:
      return 'estado-desconocido';
  }
};
</script>

<style scoped>
.sitio-detalle-container {
  padding: 1rem; 
  max-width: 1200px;
  margin: auto;
}
.header-actions {
  margin-bottom: 1.5rem;
}

.btn-volver {
  background: transparent;
  border: 1px solid #d1d5db;
  padding: 0.6rem 1.2rem;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  color: #4b5563;
  transition: all 0.2s ease;
  font-size: 0.9rem;
}

.btn-volver:hover {
  background-color: #f3f4f6;
  border-color: #9ca3af;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.sitio-header {
  text-align: center;
  margin-bottom: 2rem;
  border-bottom: 1px solid #dbdbdb;
  padding-bottom: 1.5rem;
}

.header-main {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  position: relative;
}

.sitio-nombre {
  font-size: 2rem; 
  font-weight: 700;
  margin-bottom: 0.5rem;
}
.favorite-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 0.5rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.heart-icon {
  font-size: 2rem; 
  color: #ccc;
  transition: color 0.2s ease, transform 0.2s ease;
}

.favorite-btn.is-favorite .heart-icon {
  color: #e53935;
  transform: scale(1.1);
}

.sitio-ubicacion {
  font-size: 1.1rem; 
  color: #757575;
  margin-bottom: 1rem;
}
.calificacion-promedio-container {
  margin-top: 1rem;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.1rem;
  color: #616161;
}

.calificacion-promedio-container .estrellas {
  color: #FFC107;
  font-size: 1.3rem;
  position: relative;
  top: -2px;
}

.chip-estado {
  display: inline-block;
  padding: 0.5rem 1rem;
  border-radius: 16px;
  font-weight: 600;
  color: white;
  text-transform: uppercase;
  font-size: 0.8rem;
}

.estado-bueno { background-color: #4CAF50; }
.estado-regular { background-color: #FFC107; }
.estado-malo { background-color: #F44336; }
.estado-desconocido { background-color: #9E9E9E; }

.loading-message, .error-message {
  text-align: center;
  padding: 4rem 0;
}

.media-section {
  margin-top: 2rem;
}

.portada-container {
  width: 100%;
  margin-bottom: 2rem;
}

.portada-img {
  width: 100%;
  max-height: 500px;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.galeria-container {
  margin-top: 3rem;
}

.galeria-titulo {
  font-size: 1.5rem; 
  font-weight: 600;
  margin-bottom: 1.5rem;
  text-align: center;
}

.galeria-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); 
  gap: 1rem;
}

.galeria-img {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-radius: 8px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.map-section {
  margin-top: 3rem;
  padding: 1.5rem 1rem; 
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.descripcion-section {
  margin-top: 3rem;
  padding: 1.5rem 1rem; 
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.descripcion-section .section-title {
  font-size: 1.5rem; 
  font-weight: 600;
  margin-bottom: 1.5rem;
}

.descripcion-breve {
  font-size: 1.1rem;
  line-height: 1.6;
  color: #555;
}

.descripcion-completa {
  margin-top: 1rem;
  line-height: 1.7;
  color: #333;
}

.toggle-descripcion-btn {
  margin-top: 1rem;
  background: none;
  border: none;
  color: var(--vt-c-indigo);
  font-weight: bold;
  cursor: pointer;
  padding: 0.5rem 0;
}
.tags-section {
  margin-top: 3rem;
  text-align: center;
}

.tags-section .section-title {
  font-size: 1.5rem; 
  font-weight: 600;
  margin-bottom: 1.5rem;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem;
}

.tag-chip {
  display: inline-block;
  padding: 0.6rem 1.2rem;
  border-radius: 20px;
  background-color: #eef2f7;
  color: #334155;
  font-weight: 500;
  text-decoration: none;
  transition: background-color 0.2s, transform 0.2s;
}

.tag-chip:hover {
  background-color: #dbeafe;
  transform: translateY(-2px);
}

/* --- para la Tablet --- */
@media (min-width: 768px) {
  .sitio-detalle-container {
    padding: 2rem; 
  }

  .sitio-nombre {
    font-size: 2.25rem; 
  }

  .heart-icon {
    font-size: 2.25rem;
  }

  .galeria-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); 
  }

  .map-section, .descripcion-section {
    padding: 2rem; 
  }

  .section-title, .galeria-titulo {
    font-size: 1.8rem; 
  }
}
</style>