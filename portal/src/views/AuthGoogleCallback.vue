<template>
  <div>
    <p>Procesando autenticación...</p>
  </div>
</template>

<script>
export default {
  name: 'AuthGoogleCallback',
  async mounted() {
    const params = new URLSearchParams(window.location.search);
    const accessToken = params.get('access_token_cookie');
    
    if (accessToken) {
      // Configurar la cookie para localhost (mismo dominio que el backend)
      document.cookie = `access_token_cookie=${accessToken}; path=/; domain=localhost; SameSite=Lax; Secure=false`;
      
      // Esperar un poco para que la cookie se configure
      await new Promise(resolve => setTimeout(resolve, 100));
      
      try {
        await this.$store.dispatch('auth/fetchUser');
      } catch (e) {
        console.error('Error al autenticar:', e);
        // Limpiar cookie inválida
        document.cookie = 'access_token_cookie=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT';
        alert('Error al autenticar. Por favor, intente nuevamente.');
      }
      
      this.$router.push({ path: '/' });
    } else {
      alert('No se recibió el token de autenticación');
      window.location.href = '/';
    }
  }
}
</script>