<template>
  <div class="nueva-resena-container">
    <div class="header">
      <h1>Nueva Reseña</h1>
      <p class="subtitle">Comparte tu experiencia sobre este sitio histórico</p>
    </div>

    <!-- Mensaje de Éxito -->
    <div v-if="successMessage" class="success-message">
      <p>{{ successMessage }}</p>
      <router-link :to="`/sitios/${sitioId}`" class="btn-volver">
        ← Volver al sitio
      </router-link>
    </div>

    <!-- Formulario -->
    <form v-else @submit.prevent="handleSubmit" class="resena-form">
      <!-- Clasificación por Estrellas -->
      <div class="form-group">
        <label for="clasificacion">Tu Puntuación:</label>
        <div class="star-rating">
          <span
            v-for="star in 5"
            :key="star"
            class="star"
            :class="{ 'filled': star <= clasificacion }"
            @click="setClasificacion(star)"
            @mouseover="hoverClasificacion = star"
            @mouseleave="hoverClasificacion = 0"
          >
            ★
          </span>
        </div>
      </div>

      <!-- Contenido de la Reseña -->
      <div class="form-group">
        <label for="contenido">Tu Reseña:</label>
        <textarea
          id="contenido"
          v-model="contenido"
          rows="8"
          placeholder="Escribe aquí tu reseña."
          required
        ></textarea>
      </div>

      <!-- Mensaje de Error -->
      <div v-if="error" class="error-message">
        <p>{{ error }}</p>
      </div>

      <!-- Botones de Acción -->
      <div class="form-actions">
        <router-link :to="`/sitios/${sitioId}`" class="btn btn-secondary">
          Cancelar
        </router-link>
        <button type="submit" class="btn btn-primary" :disabled="isLoading">
          {{ isLoading ? 'Enviando...' : 'Enviar Reseña' }}
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/services/api';
import { getUserJWT } from '@/services/apiLogin';
import { useStore } from 'vuex'

const store = useStore()
const user = computed(() => store.state.auth.user)

const route = useRoute();
const sitioId = route.params.id;

const clasificacion = ref(0);
const hoverClasificacion = ref(0); // Para el efecto visual de las estrellas
const contenido = ref('');
const isLoading = ref(false);
const error = ref(null);
const successMessage = ref(null);

const setClasificacion = (star) => {
  clasificacion.value = star;
};

const handleSubmit = async () => {
  // Validación simple
  if (clasificacion.value === 0) {
    error.value = "Por favor, selecciona una puntuación de 1 a 5 estrellas.";
    return;
  }
  if (!contenido.value.trim()) {
    error.value = "El contenido de la reseña no puede estar vacío.";
    return;
  }

  isLoading.value = true;
  error.value = null;

  try {
    const reseñaData = {
      clasificacion: clasificacion.value,
      contenido: contenido.value.trim(),
      sitio_id: parseInt(sitioId, 10),
      usuario_id: user.value.id, 
    };
    

    await api.createResena(reseñaData);

    successMessage.value = "¡Gracias por tu reseña! Ha sido enviada y está pendiente de aprobación por un moderador.";
  } catch (err) {
    console.error("Error al crear la reseña:", err);
    error.value = err.response?.data?.message || "Ocurrió un error inesperado al enviar tu reseña.";
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.nueva-resena-container {
  padding: 2rem;
  max-width: 800px;
  margin: 2rem auto;
  background-color: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.header {
  text-align: center;
  margin-bottom: 2.5rem;
  padding-bottom: 1.5rem;
}

.header h1 {
  font-size: 2.2rem;
  color: #333;
  margin-bottom: 0.5rem;
}

.subtitle {
  font-size: 1rem;
  color: #757575;
}

.resena-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: #444;
}

.star-rating {
  display: flex;
  gap: 0.5rem;
}

.star {
  font-size: 2.5rem;
  color: #ccc;
  cursor: pointer;
  transition: color 0.2s, transform 0.2s;
}

.star:hover,
.star.filled {
  color: #FFC107;
}

.star:hover {
  transform: scale(1.2);
}

textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 1rem;
  line-height: 1.5;
  resize: vertical;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 1rem;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
  transition: background-color 0.2s;
}

.btn-primary {
  background-color: #1976d2;
  color: white;
}

.btn-primary:hover {
  background-color: #1565c0;
}

.btn-primary:disabled {
  background-color: #a0a0a0;
  cursor: not-allowed;
}

.btn-secondary {
  background-color: #e0e0e0;
  color: #333;
}

.btn-secondary:hover {
  background-color: #bdbdbd;
}

.error-message, .success-message {
  padding: 1rem;
  border-radius: 6px;
  text-align: center;
}

.error-message {
  background-color: #ffebee;
  color: #c62828;
}

.success-message {
  background-color: #e8f5e9;
  color: #2e7d32;
}

.btn-volver {
  display: inline-block;
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  background-color: #1976d2;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-volver:hover {
  background-color: #1565c0;
}
</style>
