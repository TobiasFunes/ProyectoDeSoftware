import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite' // Importar loadEnv
import vue from '@vitejs/plugin-vue'

// La función defineConfig ahora recibe un objeto de configuración
export default defineConfig(({ mode }) => {
    // Cargar variables de entorno específicas del modo (dev, prod)
    const env = loadEnv(mode, process.cwd(), '');

    // Si estás en desarrollo, queremos apuntar al backend local (VITE_API_URL)
    const PROXY_TARGET = env.VITE_API_URL; 

    return {
        plugins: [
            vue(),
        ],
        resolve: {
            alias: {
                '@': fileURLToPath(new URL('./src', import.meta.url))
            }
        },
        // Configuración de Proxy para Desarrollo
        server: {
            proxy: {
                '/api': {
                    // Usamos la URL local para el desarrollo
                    target: PROXY_TARGET,
                    changeOrigin: true,
                    secure: false, // Desactivar seguridad SSL para el backend local HTTP
                    // Opcional: reescribir la ruta si es necesario
                    // rewrite: (path) => path.replace(/^\/api/, ''), 
                }
            }
        }
    };
});