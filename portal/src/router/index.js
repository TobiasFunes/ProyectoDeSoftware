import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/sitios',
      name: 'sitios',
      component: () => import('../views/SitiosView.vue')
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('../views/ProfileView.vue')
    },
    {
    path: '/sitios/:id',
    name: 'SitioDetalle',
    component: () => import('../views/Sitios/SitioDetalle.vue')
    },
    {
    path: '/sitios/:id/nueva-resena',
    name: 'NuevaResena',
    component: () => import('../views/Reseñas/NewReseñaForm.vue')
    }
  ]
})

export default router
