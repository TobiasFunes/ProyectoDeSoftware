<template>
  <div class="sitio-card">
    <div class="card-image">
      <img 
        :src="imagenUrl" 
        :alt="sitio.nombre_sitio"
        @error="onImageError"
      />
    </div>
    <div class="card-content">
      <h3 class="card-title">{{ sitio.nombre_sitio }}</h3>
      
      <div class="card-location">
        <span class="icon">📍</span>
        <span>{{ sitio.ciudad }}, {{ sitio.provincia }}</span>
      </div>
      
      <div class="card-estado" v-if="sitio.estado_conservacion">
        <span class="label">Estado:</span>
        <span :class="['estado-badge', `estado-${sitio.estado_conservacion.toLowerCase()}`]">
          {{ sitio.estado_conservacion }}
        </span>
      </div>
      
      <div class="card-tags" v-if="sitio.tags && sitio.tags.length > 0">
        <span class="tag" v-for="tag in sitio.tags.slice(0, 5)" :key="tag.id">
          {{ tag.nombre }}
        </span>
      </div>
      
      <router-link :to="`/sitios/${sitio.id}`" class="card-link">
        Ver detalles
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const props = defineProps({
  sitio: {
    type: Object,
    required: true
  }
});

const imageError = ref(false);

// Imagen por defecto si no hay portada
const placeholderImage = 'https://placehold.co/400x300/e5e5e5/666666?text=Sin+imagen';

const imagenUrl = computed(() => {
  if (imageError.value) {
    return placeholderImage;
  }
  
  // Intentar obtener la imagen de portada
  if (props.sitio.imagen_portada?.url) {
    return props.sitio.imagen_portada.url;
  }    
  // Si no hay ninguna imagen, usar placeholder
  return placeholderImage;
});

const onImageError = () => {
  console.error('Error al cargar imagen:', imagenUrl.value);
  imageError.value = true;
};
</script>

<style scoped>
.sitio-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.sitio-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
  border-color: var(--vt-c-indigo);
}

.card-image {
  width: 100%;
  height: 200px;
  overflow: hidden;
  background-color: #f0f0f0;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.sitio-card:hover .card-image img {
  transform: scale(1.05);
}

.card-content {
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.card-title {
  margin: 0 0 0.75rem 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--color-heading);
  line-height: 1.3;
}

.card-location {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #ffffff;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.card-location .icon {
  font-size: 1rem;
}

.card-estado {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
  font-size: 0.9rem;
}

.card-estado .label {
  color: #ffffff;
  font-weight: 500;
}

.estado-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

.estado-excelente {
  background-color: #d4edda;
  color: #155724;
}

.estado-bueno {
  background-color: #d1ecf1;
  color: #0c5460;
}

.estado-regular {
  background-color: #fff3cd;
  color: #856404;
}

.estado-malo {
  background-color: #f8d7da;
  color: #721c24;
}

.card-description {
  color: var(--color-text);
  font-size: 0.95rem;
  line-height: 1.6;
  margin: 0.75rem 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0.75rem 0;
}

.tag {
  background-color: var(--vt-c-indigo);
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.card-link {
  display: inline-block;
  margin-top: auto;
  padding-top: 0.75rem;
  color: rgb(255, 255, 255);
  font-weight: 600;
  text-decoration: none;
  transition: color 0.2s;
  text-align: center;
  width: 100%;
}

.card-link:hover {
  color: var(--vt-c-indigo-dark);
  text-decoration: underline;
}

/* Mobile */
@media (max-width: 768px) {
  .card-image {
    height: 180px;
  }
  
  .card-content {
    padding: 1rem;
  }
  
  .card-title {
    font-size: 1.1rem;
  }
}
</style>
