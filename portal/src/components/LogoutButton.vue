<template>
    <div>
        <button class="login-btn" @click="cerrarSesion">Cerrar sesión</button>
    </div>
</template>

<script>
import { mapActions } from 'vuex';

export default {
    name: 'LogoutButton',
    methods: {
        ...mapActions('auth', ['logoutUser']),
        cerrarSesion() {
            this.logoutUser();
            window.location.href = '/';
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