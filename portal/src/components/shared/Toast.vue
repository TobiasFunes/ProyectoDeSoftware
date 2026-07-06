<template>
  <transition name="toast-fade">
    <div v-if="visible" :class="['toast-container', type]">
      <p class="toast-message">{{ message }}</p>
    </div>
  </transition>
</template>

<script setup>
import { ref } from 'vue';

const visible = ref(false);
const message = ref('');
const type = ref('info'); // 'info', 'success', 'warning', 'error'
let timeoutId = null;

const show = (msg, toastType = 'info', duration = 3000) => {
  // Si ya hay un toast, lo limpiamos para mostrar el nuevo
  if (timeoutId) {
    clearTimeout(timeoutId);
  }

  message.value = msg;
  type.value = toastType;
  visible.value = true;

  timeoutId = setTimeout(() => {
    hide();
  }, duration);
};

const hide = () => {
  visible.value = false;
  if (timeoutId) {
    clearTimeout(timeoutId);
    timeoutId = null;
  }
};

// Exponer el método `show` para que el componente padre pueda llamarlo
defineExpose({
  show,
});
</script>

<style scoped>
.toast-container {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 1rem 2rem;
  border-radius: 8px;
  color: white;
  font-weight: 600;
  z-index: 1000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  text-align: center;
}

/* Tipos de Toast */
.toast-container.info {
  background-color: #2196F3; /* Azul */
}
.toast-container.success {
  background-color: #4CAF50; /* Verde */
}
.toast-container.warning {
  background-color: #FFC107; /* Ámbar */
  color: #333;
}
.toast-container.error {
  background-color: #F44336; /* Rojo */
}

.toast-fade-enter-active,
.toast-fade-leave-active {
  transition: opacity 0.5s, transform 0.5s;
}

.toast-fade-enter-from,
.toast-fade-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(20px);
}
</style>

