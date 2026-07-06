<template>
  <div class="map-container">
    <l-map
      ref="map"
      v-model:zoom="zoom"
      :center="[lat, lon]"
      :use-global-leaflet="false"
    >
      <l-tile-layer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        layer-type="base"
        name="OpenStreetMap"
        attribution="&copy; <a href='http://www.openstreetmap.org/copyright'>OpenStreetMap</a>"
      ></l-tile-layer>

      <l-marker :lat-lng="[lat, lon]">
        <l-tooltip>
          <strong>{{ siteName }}</strong>
          <p>{{ siteDescription }}</p>
        </l-tooltip>
      </l-marker>
    </l-map>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import "leaflet/dist/leaflet.css";
import { LMap, LTileLayer, LMarker, LTooltip } from "@vue-leaflet/vue-leaflet";

defineProps({
  lat: {
    type: Number,
    required: true,
  },
  lon: {
    type: Number,
    required: true,
  },
  siteName: {
    type: String,
    default: 'Ubicación del sitio'
  },
  siteDescription: {
    type: String,
    default: ''
  }
});

const zoom = ref(14); // Zoom inicial para ver la localidad
</script>

<style scoped>
.map-container {
  height: 400px;
  width: 100%;
}
</style>