<template>
  <div class="resenas-section">
    <div class="header-con-boton">
      <h2 class="section-title">Reseñas</h2>
      <button v-if="canWriteReview" @click="irANuevaResena" class="btn-nueva-resena">
        ✍️ Escribir Reseña
      </button>
    </div>

    <!-- Estado de Carga -->
    <div v-if="isLoading" class="loading-message">
      <p>Cargando reseñas...</p>
    </div>

    <!-- Estado de Error -->
    <div v-else-if="error" class="error-message">
      <p>{{ error }}</p>
    </div>

    <!-- Sin Reseñas -->
    <div v-else-if="totalResenas === 0" class="no-resenas-message">
      <p>No hay reseñas aprobadas para este sitio aún.</p>
    </div>

    <!-- Lista de Reseñas -->
    <div v-else class="resenas-list"> 
      <div v-for="resena in paginatedResenas" :key="resena.id" class="resena-card">
        <div class="resena-header">
          <div class="usuario-info">
            <span class="usuario-nombre">
              {{ resena.usuario ? `${resena.usuario.nombre} ${resena.usuario.apellido}` : 'Usuario Anónimo' }}
            </span>
            <span class="resena-fecha">{{ formatearFecha(resena.fecha_creacion) }}</span>
          </div>
          <div class="clasificacion">
            <span v-for="n in 5" :key="n" class="estrella" :class="{ 'estrella-llena': n <= resena.clasificacion }">
              ★
            </span>
            <span class="clasificacion-numero">({{ resena.clasificacion }}/5)</span>
            <button
              v-if="isReviewOwner(resena)" 
              @click="handleDelete(resena.id)" 
              class="btn-nueva-resena"
              title="Eliminar reseña"
              style="padding: 5px; margin-left: 12px;"
            >
              🗑️
              Eliminar reseña
            </button>
          </div>
        </div>
        <div class="resena-contenido">
          <p>{{ resena.contenido }}</p>
        </div>
      </div>
    </div>

    <!-- Controles de Paginación -->
    <div v-if="totalPages > 1" class="pagination-container">
      <PaginationControls 
        :current-page="currentPage" 
        :total-pages="totalPages" 
        @page-changed="handlePageChange" 
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter } from 'vue-router';
import PaginationControls from '@/components/shared/PaginationControls.vue';
import api from '@/services/api';
import { useStore } from 'vuex';
import { getUserJWT } from '@/services/apiLogin';

// Importar la store
const store = useStore();
const isLoggedIn = computed(() => store.getters['auth/isLoggedIn']);
const user = computed(() => store.state.auth.user)

const props = defineProps({
  sitioId: {
    type: [String, Number],
    required: true
  }
});

const router = useRouter();
const emit = defineEmits(['stats-updated']);
const allResenas = ref([]); 
const isLoading = ref(true);
const error = ref(null);
const currentPage = ref(1);
const resenasPorPagina = 25;

// Propiedades computadas para la paginación en el frontend
const totalResenas = computed(() => allResenas.value.length);
const totalPages = computed(() => Math.ceil(totalResenas.value / resenasPorPagina));
const paginatedResenas = computed(() => {
  const start = (currentPage.value - 1) * resenasPorPagina;
  const end = start + resenasPorPagina;
  return allResenas.value.slice(start, end);
});

const fetchResenas = async () => {
  isLoading.value = true;
  error.value = null;
  try {
    console.log(`Cargando todas las reseñas para el sitio ID: ${props.sitioId}`);
    const response = await api.getResenasBySitio(props.sitioId);
    console.log("Respuesta de reseñas:", response.data);
    
    // Se determina si la respuesta es la lista directa o está anidada
    const listaResenas = Array.isArray(response.data) 
      ? response.data 
      : (response.data && Array.isArray(response.data.resenas) ? response.data.resenas : []);

    if (listaResenas.length > 0) {
      allResenas.value = listaResenas.filter(resena => resena.estado === 'Aprobada');
      currentPage.value = 1; 
    } else {
      allResenas.value = [];
    }
  } catch (err) {
    console.error("Error al cargar reseñas:", err);
    error.value = "No se pudieron cargar las reseñas. Intenta de nuevo más tarde.";
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  fetchResenas(); 
});

watch(allResenas, (nuevasResenasAprobadas) => {
  const total = nuevasResenasAprobadas.length;
  if (total > 0) {
    const sumaClasificaciones = nuevasResenasAprobadas.reduce((acc, resena) => acc + resena.clasificacion, 0);
    const promedio = sumaClasificaciones / total;
    
    emit('stats-updated', {
      totalResenas: total,
      calificacionPromedio: promedio
    });
  } else {
    emit('stats-updated', {
      totalResenas: 0,
      calificacionPromedio: 0
    });
  }
}, { immediate: true });

const handlePageChange = (newPage) => {
  currentPage.value = newPage;
};

const handleDelete = async (resenaId) => {
  if (!isLoggedIn.value) {
    alert("Debes iniciar sesión para eliminar una reseña.");
    return;
  }

  const confirmacion = confirm("¿Estás seguro de que deseas eliminar esta reseña?");
  if (!confirmacion) return;

  try {
    const usuarioEmail = user.value.email;
    console.log(`Eliminando reseña ID: ${resenaId} para el usuario: ${usuarioEmail}`);
    await api.deleteResena(resenaId, usuarioEmail);
    alert("Reseña eliminada exitosamente.");
    fetchResenas(); 
  } catch (err) {
    console.error("Error al eliminar la reseña:", err);
    alert("No se pudo eliminar la reseña. Intenta de nuevo más tarde.");
  }
};

const irANuevaResena = () => {
  const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar'; 
  if (isLoggedIn.value) {
    router.push(`/sitios/${props.sitioId}/nueva-resena`);
  } else {
    window.location.href = `${API_BASE_URL}/auth/google/login`; 
  }
};

// Computed: determina si el usuario puede escribir una nueva reseña
const canWriteReview = computed(() => {
  // Si el usuario no está logueado, mostramos el botón para que pueda autenticarse
  if (!isLoggedIn.value) return true;

  // Si no hay información del usuario aún, permitimos por seguridad
  if (!user.value || !user.value.id) return true;

  // Si alguna reseña (aprobada) pertenece al usuario actual, no puede escribir otra
  return !allResenas.value.some(r => r.usuario && r.usuario.id === user.value.id);
});

const isReviewOwner = (resena) => {
  console.log("Verificando propietario de la reseña:", resena);
  if (isLoggedIn.value && resena.usuario) {
    return resena.usuario.id === user.value.id;
  }
  return false;
}

const formatearFecha = (fechaISO) => {
  if (!fechaISO) return 'Fecha no disponible';
  
  const fecha = new Date(fechaISO);
  const opciones = { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  };
  
  return fecha.toLocaleDateString('es-ES', opciones);
};
</script>

<style scoped>
.resenas-section {
  margin-top: 3rem;
  padding: 2rem;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.header-con-boton {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 600;
  margin: 0;
  color: #333;
}

.btn-nueva-resena {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background-color: #1976d2;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.95rem;
  transition: background-color 0.2s, transform 0.2s;
}

.btn-nueva-resena:hover {
  background-color: #1565c0;
  transform: translateY(-2px);
}

.loading-message, .error-message, .no-resenas-message {
  text-align: center;
  padding: 2rem;
  color: #757575;
  font-size: 1rem;
}

.error-message {
  color: #F44336;
}

.resenas-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.resena-card {
  background-color: #f9fafb;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  transition: box-shadow 0.2s ease;
}

.resena-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.12);
}

.resena-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.usuario-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.usuario-nombre {
  font-weight: 600;
  font-size: 1.1rem;
  color: #333;
}

.resena-fecha {
  font-size: 0.85rem;
  color: #757575;
}

.clasificacion {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.estrella {
  color: #e0e0e0;
  font-size: 1.2rem;
}

.estrella-llena {
  color: #FFC107;
}

.clasificacion-numero {
  margin-left: 0.5rem;
  font-size: 0.9rem;
  color: #757575;
  font-weight: 500;
}

.btn-eliminar-resena {
  background: none;
  border: none;
  cursor: pointer;
  color: #9e9e9e;
  font-size: 1rem;
  padding: 0 0.5rem;
  margin-left: auto; /* Empuja el botón a la derecha */
}

.btn-eliminar-resena:hover {
  color: #e53935; /* Rojo al pasar el cursor */
}

.resena-contenido {
  line-height: 1.6;
  color: #555;
}

.resena-contenido p {
  margin: 0;
  white-space: pre-wrap;
}

.pagination-container {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid #e0e0e0;
}

/* Responsive */
@media (max-width: 640px) {
  .resenas-section {
    padding: 1rem;
  }

  .section-title {
    font-size: 1.5rem;
  }

  .resena-card {
    padding: 1rem;
  }

  .resena-header {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
