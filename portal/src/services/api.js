import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar';
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  },
  // Esto permite que el navegador envíe las cookies de sesión a Flask.
  withCredentials: true
});


apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default {
  /**
   * Obtiene la lista de sitios históricos con filtros, búsqueda y ordenamiento.
   * @param {Object} params - Parámetros de búsqueda y filtrado
   * @param {number} params.page - Número de página
   * @param {number} params.per_page - Elementos por página
   * @param {string} params.texto - Búsqueda por texto
   * @param {string} params.ciudad - Filtro por ciudad
   * @param {string} params.provincia - Filtro por provincia
   * @param {string} params.estado - Filtro por estado de conservación
   * @param {string} params.tags - IDs de tags
   * @param {string} params.orden - Campo de ordenamiento (fecha, nombre, ranking)
   * @param {string} params.direccion - Dirección del orden (asc, desc)
   * @returns {Promise} La promesa de la petición de Axios.
   */
  getSitios(params = {}) {
    // Valores por defecto
    const defaultParams = {
      page: 1,
      per_page: 9,
      orden: 'fecha',
      direccion: 'desc'
    };

    const finalParams = { ...defaultParams, ...params };

    return apiClient.get('/api/portal/sitios', { params: finalParams });
  },

  /**
   * Obtiene las opciones disponibles para los filtros.
   * Retorna: provincias, tags y estados de conservación.
   * @returns {Promise} La promesa que resuelve con las opciones de filtros.
   */
  getFiltros() {
    return apiClient.get('/api/portal/filtros');
  },

  /**
   * Obtiene los datos del usuario de la sesión actual.
   * Si el usuario no está logueado, la promesa será rechazada con un error 401.
   * @returns {Promise} La promesa que resuelve con los datos del usuario.
   */
  getCurrentUser() {
    return apiClient.get('/api/user/session');
  },

  /***
   * Obtiene un token de sesión para el usuario loggeado
   * @returns {Promise} La promesa que obtiene un token
   */
  tryAuthentication(authData) {
    return apiClient.post('/api/api/auth', authData);
  },

  /**
   * Llama a un endpoint de prueba para verificar la conexión con el backend.
   * @returns {Promise} La promesa que resuelve con un mensaje de éxito.
   */
  testConnection() {
    return apiClient.get('/api/user/test-connection');
  },

  getSitioById(sitioId) {
    return apiClient.get(`/api/portal/sitios/${sitioId}`);
  },

  /**
   * Obtiene las reseñas aprobadas de un sitio histórico específico.
   * @param {number|string} sitioId - ID del sitio histórico
   * @returns {Promise} La promesa que resuelve con las reseñas del sitio
   */
  getResenasBySitio(sitioId) {
    return apiClient.get(`/api/portal/resenas/sitio/${sitioId}`);
  },

  /**
   * Obtiene todas las reseñas de un usuario específico.
   * @param {string} usuarioEmail - Email del usuario
   * @returns {Promise} La promesa que resuelve con las reseñas del usuario
   */
  getResenasByUsuario(usuarioEmail) {
    return apiClient.get(`/api/portal/resenas/usuario/${usuarioEmail}`);
  },

  get_user_favorites(usuarioEmail) {
    return apiClient.get(`/api/user/favorites/${usuarioEmail}`);
  },

  set_favorite(sitioId, usuarioEmail) {
    return apiClient.post(`/api/user/favorites/${sitioId}/${usuarioEmail}`);
  },

  /**
   * Crea una nueva reseña para un sitio histórico.
   * @param {Object} reseñaData - Datos de la nueva reseña (clasificacion, contenido, sitio_id, usuario_id).
   * @returns {Promise} La promesa de la petición de Axios.
   */
  createResena(reseñaData) {
    return apiClient.post('/api/portal/resenas/new', reseñaData);
  },

  deleteResena(resenaId, usuarioEmail) {
    return apiClient.delete(`api/portal/resenas/delete/${resenaId}/${usuarioEmail}`);
  },

  /**
   * Obtiene sitios históricos dentro de un radio desde una ubicación.
   * @param {Object} params - Parámetros de búsqueda por ubicación
   * @param {number} params.latitud - Latitud del centro de búsqueda
   * @param {number} params.longitud - Longitud del centro de búsqueda
   * @param {number} params.radio - Radio de búsqueda en kilómetros
   * @returns {Promise} La promesa que resuelve con los sitios encontrados
   */
  getSitiosByLocation(params) {
    return apiClient.post('/api/portal/sitios/location', params);
  },

};
