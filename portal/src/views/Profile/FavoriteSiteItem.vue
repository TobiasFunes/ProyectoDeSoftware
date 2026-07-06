<template>
  <div class="favorite-item">
    <img :src="imageUrl" :alt="displayName" class="site-image" />
    <div class="site-info">
      <h4 class="site-name">{{ displayName }}</h4>
      <p class="site-city">{{ displayCity }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  site: { type: Object, required: true }
});

// Nombre mostrado: priorizar `nombre_sitio`, luego `name` por compatibilidad
const displayName = computed(() => props.site?.nombre_sitio || props.site?.name || 'Sitio sin nombre');
// Ciudad mostrado: `ciudad` o fallback vacío
const displayCity = computed(() => props.site?.ciudad || props.site?.city || '');

// Imagen: usar la primera imagen de `imagenes` -> `url`, o un placeholder
const imageUrl = computed(() => {
  const imgs = props.site?.imagenes;
  if (Array.isArray(imgs) && imgs.length > 0) return imgs[0].url || '';
  return '';
});
</script>

<style scoped>
.favorite-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  border: 1px solid var(--color-border);
  background-color: var(--color-background-soft);
  padding: 0.75rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}
.site-image {
  width: 120px;
  height: 60px;
  border-radius: 4px;
  object-fit: cover;
}
.site-name {
  margin: 0;
  color: var(--color-heading);
}
.site-city {
  margin: 0;
  font-size: 0.9rem;
  color: var(--color-text-mute);
}

/* Asegurarse de que el nombre del sitio no se salga */
img[alt] {
  text-overflow: ellipsis;
  overflow: hidden;
  /* white-space: nowrap; */ /* Quiero ver como hacer que esto se vea mejor luego */
}
</style>