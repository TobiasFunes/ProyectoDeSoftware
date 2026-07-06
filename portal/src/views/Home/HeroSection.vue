<template>
  <section class="hero">
    <div class="hero-content">
      <h1>Descubre un Patrimonio Histórico</h1>
      <p>Explora, conoce y valora los sitios históricos que nos rodean.</p>
      <div class="search-bar">
        <input 
          v-model="searchQuery" 
          @keyup.enter="buscar"
          type="text" 
          placeholder="Ingresa el nombre de un sitio o una descripción de uno" 
        />
        <button @click="buscar">Buscar</button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const searchQuery = ref('');

const buscar = () => {
  if (searchQuery.value.trim()) {
    router.push({
      path: '/sitios',
      query: { texto: searchQuery.value.trim() }
    });
  } else {
    router.push('/sitios');
  }
};
</script>

<style scoped>
.hero {
  background: url('https://images.unsplash.com/photo-1528563307393-4e80569359c2?q=80&w=1974&auto=format&fit=crop') no-repeat center center/cover;
  color: white;
  padding: 100px 20px;
  text-align: center;
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background-color: #2c2c2c; /* Fondo de fallback y para la capa */
  margin-bottom: 2rem;
}

.hero::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5); /* Capa oscura para mejorar legibilidad */
}

.hero-content {
  position: relative;
  z-index: 1;
}

.hero h1 {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
}

.search-bar {
  margin-top: 2rem;
  display: flex;
  justify-content: center;
}

.search-bar input {
  width: 50%;
  padding: 0.75rem;
  border: none;
  border-radius: 4px 0 0 4px;
}

.search-bar button {
  padding: 0.75rem 1.5rem;
  border: none;
  background-color: rgb(47, 193, 71);
  color: rgb(0, 0, 0);
  cursor: pointer;
  border-radius: 0 4px 4px 0;
}
</style>