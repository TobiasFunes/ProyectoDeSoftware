<template>
  <div class="user-activity">
    <h3>Mis reseñas</h3>

    <div v-if="loading">Cargando reseñas...</div>

    <div v-else-if="user" >
      <ul v-if="resenas.length" class="reviews-list">
        <li v-for="r in resenas" :key="r.id" class="review-item">
          <div class="review-header">
            <div class="site-name">{{ r.sitio ? r.sitio.nombre_sitio : 'Sitio desconocido' }}</div>
            <div class="rating">{{ r.clasificacion }} <span class="star">★</span></div>
          </div>

          <div class="review-meta">
            <span class="date">{{ formatDate(r.fecha_creacion) }}</span>
          </div>

          <div class="review-excerpt">{{ excerpt(r.contenido, 140) }}</div>
        </li>
      </ul>

      <div v-else class="empty">Aún no escribiste reseñas.</div>
    </div>
  </div>
</template>

<script setup>
import api from '@/services/api.js'
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'

const store = useStore()
const user = computed(() => store.state.auth.user)
const resenas = ref([])
const loading = ref(true)
const error = ref(null)

function excerpt(text, max = 120) {
  if (!text) return ''
  if (text.length <= max) return text
  return text.slice(0, max).trim() + '…'
}

function formatDate(iso) {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    return d.toLocaleString()
  } catch (e) {
    return iso
  }
}

onMounted(async () => {
  loading.value = true;
  try {
    // Obtener usuario actual (usa cookies/session)
    //const current = await api.getCurrentUser()
    const userEmail = user.value?.email
    if (!userEmail) {
      error.value = 'Usuario no autenticado.'
      return
    }

    console.log('Cargando reseñas para usuario:', userEmail)

    const resp = await api.getResenasByUsuario(userEmail)
    resenas.value = resp?.data?.resenas || []
  } catch (e) {
    console.error('Error cargando reseñas de usuario', e)
    error.value = 'Error cargando reseñas.'
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.user-activity {
  background-color: var(--color-background-soft);
  border-radius: 8px;
  padding: 2rem;
  border: 1px solid var(--color-border);
}

.user-activity h3 {
  margin-top: 0;
  color: var(--color-heading);
  border-bottom: 1px solid var(--color-border);
  padding-bottom: 0.5rem;
  margin-bottom: 1.5rem;
}

.user-activity ul {
  list-style: none;
  padding: 0;
}

.user-activity li {
  margin-bottom: 1rem;
}

.reviews-list .review-item {
  padding: 1rem;
  border-bottom: 1px solid var(--color-border);
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.site-name {
  font-weight: 600;
}

.rating {
  background: var(--color-accent-soft);
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
}

.review-meta .date {
  color: var(--color-text-mute);
  font-size: 0.9rem;
}

.review-excerpt {
  margin-top: 0.5rem;
}

.empty {
  color: var(--color-text-mute);
  padding: 1rem;
}

.user-activity small {
  color: var(--color-text-mute);
}

.error {
  color: var(--color-danger, #c00);
}
</style>