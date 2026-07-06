<script setup>
import { RouterLink, RouterView } from 'vue-router'
import AppFooter from './views/Home/FooterView.vue';
import AppHeader from './views/Home/HeaderView.vue';
</script>

<template>
  <header>
    <AppHeader />
  </header>

  <main>
    <RouterView />
  </main>
  <AppFooter />
</template>

<script>
import { mapActions } from 'vuex';

export default {
  name: 'App',
  methods: {
    ...mapActions('auth', ['fetchUser', 'setAuthData']),
  },
  async mounted() {
    // Verificar si venimos del login de Google
    const urlParams = new URLSearchParams(window.location.search);
    const authToken = urlParams.get('auth_token');
    
    if (authToken) {
      try {
        console.log('✅ Login con Google exitoso, obteniendo datos...');
        
        // Hacer petición al backend para obtener los datos de autenticación
        const { apiLoginService } = await import('@/services/apiLogin');
        const response = await apiLoginService.get(`/api/api/google/auth_data/${authToken}`);
        
        if (response.data && response.data.token) {
          console.log('✅ Datos de autenticación recibidos');
          
          // Guardar token y usuario en el store
          await this.setAuthData(response.data);
          
          // Limpiar la URL
          window.history.replaceState({}, document.title, window.location.pathname);
          
          console.log('✅ Sesión iniciada correctamente');
          return;
        }
      } catch (error) {
        console.error('❌ Error al obtener datos de autenticación:', error);
        // Limpiar la URL incluso si hay error
        window.history.replaceState({}, document.title, window.location.pathname);
      }
    }
    
    // Si hay token en localStorage, intentar obtener el usuario
    const token = localStorage.getItem('access_token');
    if (token) {
      try {
        await this.fetchUser();
        console.log("✅ Sesión iniciada automáticamente.");
      } catch (error) {
        console.log("ℹ️ Usuario no autenticado o token inválido.");
      }
    }
  }
}
</script>