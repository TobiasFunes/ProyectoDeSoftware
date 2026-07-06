<template>
  <div class="user-activity">
    <h3>Actividad Reciente</h3>
    <ul>
      <li>
        <p>Escribió una reseña para <strong>"Catedral de La Plata"</strong></p>
        <small>hace 2 días</small>
      </li>
      <li>
        <p>Guardó <strong>"Museo del Automóvil"</strong> en sus favoritos.</p>
        <small>hace 5 días</small>
      </li>
      <li>
        <p>Escribió una reseña para <strong>"Casa Curutchet"</strong></p>
        <small>hace 1 semana</small>
      </li>
    </ul>
  </div>
</template>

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

.user-activity small {
  color: var(--color-text-mute);
}
</style>