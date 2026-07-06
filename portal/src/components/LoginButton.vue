<template>
    <div>
        <button class="login-btn" @click="iniciarSesion">Iniciar sesión con Google</button>
    </div>
</template>

<script>
import { mapGetters } from 'vuex';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://admin-grupo30.proyecto2025.linti.unlp.edu.ar'; 

export default {
    name: 'LoginButton',
    computed: {
        ...mapGetters({
            authUser: 'auth/user',
        })
    },
    methods: {
        iniciarSesion() {
            window.location.href = `${API_BASE_URL}/auth/google/login`;
        }
    }
}
</script>

<style scoped>

.login-btn {
    background: #18181b;
    color: #fff;
    border: 1px solid #444;
    border-radius: 6px;
    padding: 0.5rem 1.2rem;
    font-size: 1rem;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.2s, border 0.2s;
}
.login-btn:hover {
    background: #232326;
    border-color: #666;
}
</style>