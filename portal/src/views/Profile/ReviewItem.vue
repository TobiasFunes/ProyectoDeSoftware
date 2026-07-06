<template>
  <div class="review-item">
    <div class="review-header">
      <h4 class="site-name">{{ review.siteName }}</h4>
      <span class="review-date">{{ review.date }}</span>
    </div>
    <div class="review-rating">
      <span v-for="n in 5" :key="n" class="star" :class="{ filled: n <= review.rating }">★</span>
    </div>
    <p class="review-excerpt">{{ review.excerpt }}</p>
  </div>
</template>

<script setup>
defineProps({
  review: Object,
});
</script>

<style scoped>
.review-item {
  border: 1px solid var(--color-border);
  background-color: var(--color-background-soft);
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}
.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
.site-name {
  margin: 0;
  font-size: 1.1rem;
  color: var(--color-heading);
}
.review-date {
  font-size: 0.8rem;
  color: var(--color-text-mute);
}
.review-rating {
  margin-bottom: 0.75rem;
}
.star {
  color: var(--color-border);
  font-size: 1.2rem;
}
.star.filled {
  color: #ffc107;
}
</style>