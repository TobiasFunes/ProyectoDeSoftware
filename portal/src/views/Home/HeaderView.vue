<script setup>
import { RouterLink } from 'vue-router'
import LoginButton from '@/components/LoginButton.vue'
import LogoutButton from '@/components/LogoutButton.vue'
</script>

<template>
    <header>
        <div class="wrapper">
            <img alt="Portal logo" class="logo" src="@/assets/logo_repo.png" width="50" height="50" />
            <nav>
                <RouterLink to="/">Home</RouterLink>
                <RouterLink v-if="isLoggedIn" to="/profile">Perfil</RouterLink>
            </nav>
        </div>
    <LoginButton v-if="!isLoggedIn" />
    <LogoutButton v-if="isLoggedIn" />
    </header>
</template>

<script>
import { mapGetters } from 'vuex';

export default {
    name: 'LogoutButton',
        computed: {
            ...mapGetters({
                isLoggedIn: 'auth/isLoggedIn'
            })
        }
}
</script>