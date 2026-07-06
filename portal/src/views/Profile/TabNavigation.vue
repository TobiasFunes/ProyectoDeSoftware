<template>
  <div class="tab-navigation">
    <button
      :class="{ active: activeTab === 'reviews' }"
      @click="$emit('selectTab', 'reviews')"
    >
      Mis Reseñas
    </button>
    <button
      :class="{ active: activeTab === 'favorites' }"
      @click="$emit('selectTab', 'favorites')"
    >
      Mis Sitios Favoritos
    </button>
  </div>
</template>

<script setup>
defineProps({
  activeTab: String,
});
defineEmits(['selectTab']);
</script>

<style scoped>
.tab-navigation {
  display: flex;
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 1.5rem;
}
.tab-navigation button {
  padding: 0.75rem 1.5rem;
  border: none;
  background: none;
  cursor: pointer;
  font-size: 1rem;
  color: var(--color-text-mute);
  border-bottom: 2px solid transparent;
}
.tab-navigation button.active {
  color: var(--color-heading);
  border-bottom-color: var(--vt-c-indigo);
}
</style>