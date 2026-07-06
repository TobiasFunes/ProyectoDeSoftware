import { apiLoginService } from "@/services/apiLogin";

const namespaced = true;

const state = {
    user: {},
    isLoggedIn: false,
    token: localStorage.getItem('access_token') || null
};

const getters = {
    isLoggedIn: state => state.isLoggedIn,
    user: state => state.user,
    token: state => state.token
};

const actions = {
    async loginUser({ dispatch }, user) {
        await apiLoginService.get('/api/api/login_jwt', user);
        await dispatch('fetchUser')
    },
    async fetchUser({ commit, state }) {
        try {
            if (!state.token) {
                throw new Error('No token available');
            }
            // El token se enviará automáticamente en el header Authorization
            const response = await apiLoginService.get('/api/api/user_jwt');
            
            if (response.data) {
                commit('setUser', response.data);
                return response.data;
            }
        } catch (error) {
            commit('logoutUserState');
            throw error;
        }
    },
    setAuthData({ commit }, { token, user }) {
        commit('setToken', token);
        commit('setUser', user);
    },
    async logoutUser({ commit }) {
        commit('logoutUserState');
    }
};

const mutations = {
    setToken(state, token) {
        state.token = token;
        if (token) {
            localStorage.setItem('access_token', token);
        } else {
            localStorage.removeItem('access_token');
        }
    },
    setUser(state, user) {
        if (user && typeof user === 'object' && (user.id || user.email)) {
            state.isLoggedIn = true;
            state.user = user;
        } else {
            console.warn('⚠️ setUser llamado con datos inválidos, ignorando:', user);
        }
    },
    logoutUserState(state) {
        state.isLoggedIn = false;
        state.user = {};
        state.token = null;
        localStorage.removeItem('access_token');
        sessionStorage.removeItem('auth_data');
    }
};

export default {
    namespaced,
    state,
    getters,
    actions,
    mutations
}