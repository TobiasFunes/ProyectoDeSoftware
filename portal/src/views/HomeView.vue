<script setup>
import HeroSection from './Home/HeroSection.vue';
import FeaturedSites from './Home/FeaturedSites.vue';
import SitiosMejorPuntuados from '@/components/Sitios/SitiosMejorPuntuados.vue';
import UltimosSitiosAgregados from '@/components/Sitios/UltimosSitiosAgregados.vue';
import SitiosFavoritos from '@/components/Sitios/SitiosFavoritos.vue';
</script>

<template>
  <main>
    <HeroSection />
    <div class="main-content">
      <SitiosMejorPuntuados />
      <UltimosSitiosAgregados />
      <SitiosFavoritos />
    </div>
    <FeaturedSites />
  </main>
</template>

<style scoped>
.home-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem;
}

.main-content {
  margin-top: 2rem;
}
</style>