<template>
  <div class="empty-state">
    <p>{{ message }}</p>
  </div>
</template>

<script setup>
defineProps({
  message: String,
});
</script>

<style scoped>
.empty-state {
  border: 2px dashed var(--color-border);
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  color: var(--color-text-mute);
}
</style>