<template>
  <router-link :to="`/sitios/${sitio.id}`" class="sitio-card">
    <div class="card-imagen-container">
      <img :src="coverImageUrl" :alt="`Imagen de ${sitio.nombre_sitio}`" class="card-imagen" />
      <div v-if="sitio.promedio_valoracion > 0" class="card-rating">
        ★ {{ sitio.promedio_valoracion.toFixed(1) }}
      </div>
    </div>
    <div class="card-content">
      <h3 class="card-titulo">{{ sitio.nombre_sitio }}</h3>
      <p class="card-ubicacion">{{ sitio.ciudad }}, {{ sitio.provincia }}</p>
    </div>
  </router-link>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  sitio: {
    type: Object,
    required: true
  }
});

const coverImageUrl = computed(() => {
  if (props.sitio.imagen_portada) {
    return props.sitio.imagen_portada.url;
  }
  if (props.sitio.imagenes && props.sitio.imagenes.length > 0) {
    return props.sitio.imagenes[0].url;
  }
  return 'https://via.placeholder.com/300x200?text=Sin+Imagen'; // Placeholder
});
</script>

<style scoped>
.sitio-card {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
  text-decoration: none;
  color: inherit;
  background-color: #fff;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  display: flex;
  flex-direction: column;
}

.sitio-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-imagen-container {
  position: relative;
  width: 100%;
  padding-top: 66.66%; /* Proporción 3:2 */
}

.card-imagen {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-rating {
  position: absolute;
  top: 0.75rem;
  right: 0.75rem;
  background-color: rgba(0, 0, 0, 0.7);
  color: #fff;
  padding: 0.25rem 0.6rem;
  border-radius: 12px;
  font-size: 0.9rem;
  font-weight: 600;
}

.card-content {
  padding: 1rem;
  flex-grow: 1;
}

.card-titulo {
  margin: 0 0 0.5rem;
  font-size: 1.1rem;
  font-weight: 600;
}

.card-ubicacion {
  margin: 0;
  font-size: 0.9rem;
  color: #718096;
}
</style>
