import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar'; 

const apiLoginService = axios.create({
  baseURL: API_BASE_URL, 
  headers: {
    'Content-Type': 'application/json'
  }
});

// Interceptor para agregar el token JWT a todas las peticiones
apiLoginService.interceptors.request.use(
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

const getUserJWT = () => {
  return apiLoginService.get('/api/api/user_jwt');
};

export { apiLoginService, getUserJWT };