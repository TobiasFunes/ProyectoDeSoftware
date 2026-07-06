<template>
  <main>
    <h1>Mapa Interactivo</h1>
    <l-map
      ref="map"
      v-model:zoom="zoom"
      :center="center"
      @update:zoom="zoomUpdated"
      @update:center="centerUpdated"
      style="height: 600px; width: 100%;"
    >
      <l-tile-layer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        layer-type="base"
        name="OpenStreetMap"
      ></l-tile-layer>

      <l-control>
        <button v-if="showUpdateRadiusButton" @click="updateSearchRadius">
          Actualizar Radio de Búsqueda
        </button>
      </l-control>
      
      <l-circle :lat-lng="radiusCenter" :radius="radius" color="green" />
      
      <l-marker v-for="sitio in sitios" :key="sitio.id" :lat-lng="[sitio.latitud, sitio.longitud]">
        <l-popup>
          <h3>{{ sitio.nombre_sitio }}</h3>
          <p>{{ sitio.descripcion_breve }}</p>
        </l-popup>
      </l-marker>
    </l-map>
  </main>
</template> 

<script>
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { LControl, LCircle, LMap, LTileLayer, LMarker, LPopup } from '@vue-leaflet/vue-leaflet';

// Fix para los íconos de Leaflet
import iconUrl from 'leaflet/dist/images/marker-icon.png';
import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png';
import shadowUrl from 'leaflet/dist/images/marker-shadow.png';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl,
  iconUrl,
  shadowUrl,
});

export default {
  components: {
    LMap,
    LTileLayer,
    LMarker,
    LPopup,
    LCircle,
    LControl
  },
  props: {
    sitios: {
      type: Array,
      default: () => []
    },
    resetMap: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      zoom: 5,
      center: [-38.4161, -63.6167],
      radiusCenter: [-38.4161, -63.6167],
      radius: 0, 
      showErrorMMessage: false
    };
  },
  watch: {
    resetMap(newVal) {
      if (newVal) {
        this.resetToInitialState();
      }
    }
  },
  computed: {
    showUpdateRadiusButton() {
      // Siempre mostrar el botón si no hay radio (primera búsqueda)
      if (this.radius === 0) return true;
      
      // Mostrar botón si el centro cambió O si el radio calculado es diferente al actual
      const hasChanges = this.centerHasChanged() || this.radius !== this.calculateNewRadius();
      return hasChanges;
    },
  },
  methods: {
    zoomUpdated(newZoom) {
      this.zoom = newZoom;
    },
    centerUpdated(newCenter) {
      this.center = [newCenter.lat, newCenter.lng];
    },
    async updateSearchRadius() {
      this.radius = this.calculateNewRadius();
      this.radiusCenter = this.center;
      
      this.$emit('area-actualizada', {
        latitud: this.radiusCenter[0],
        longitud: this.radiusCenter[1],
        radio: this.radius
      });

    },
    calculateNewRadius() {
      const minRadius = 50;
      const maxRadius = 5000000;
      const referenceZoom = 15;
      const referenceRadius = 700;

      const scale = Math.pow(2, referenceZoom - this.zoom);

      return Math.round(Math.max(minRadius, Math.min(maxRadius, referenceRadius * scale)));
    },
    centerHasChanged() {
        return this.radiusCenter[0] !== this.center[0] || this.radiusCenter[1] !== this.center[1];
    },
    resetToInitialState() {
      this.radius = 0;
      this.radiusCenter = [-38.4161, -63.6167];
      this.center = [-38.4161, -63.6167];
      this.zoom = 5;
      
      // Forzar al mapa a moverse a la posición inicial
      this.$nextTick(() => {
        if (this.$refs.map && this.$refs.map.leafletObject) {
          this.$refs.map.leafletObject.setView([-38.4161, -63.6167], 5);
        }
      });
    }
  }
};

</script>

<style scoped>
.map-container {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
}

.map-wrapper {
  background: white;
  border-radius: 8px;
  padding: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.map-wrapper h1 {
  text-align: center;
  margin-bottom: 1rem;
  color: var(--color-heading);
}
</style>