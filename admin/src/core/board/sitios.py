from __future__ import annotations
from datetime import datetime, timezone
from src.core.board.historial import HistorialModificaciones
from src.core.board.imagenSitios import Imagen
from src.core.database import Base
from sqlalchemy import Integer, String, Float, Boolean, DateTime, Enum as SAEnum, Table, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2.types import Geometry
from src.core.board.enums import EstadoConservacionEnum, CategoriaSitioEnum, ReseñaEstado
from geoalchemy2.shape import to_shape
from typing import TYPE_CHECKING
from src.core.board.tags import Tags

#Hago esto para que no me aparezca HistorialModificaciones como una advertencia 
if TYPE_CHECKING:
    from .historial import HistorialModificaciones
    from .reseñas import Reseñas
    from src.core.models.usuario import Usuario


class SitioHistorico(Base):
    __tablename__ = 'sitios_historicos'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre_sitio: Mapped[str] = mapped_column(String(200), nullable=True)
    descripcion_breve: Mapped[str] = mapped_column(String(500), nullable=True)
    descripcion_completa: Mapped[str] = mapped_column(String, nullable=True)
    ciudad: Mapped[str] = mapped_column(String(100), nullable=True)
    provincia: Mapped[str] = mapped_column(String(100), nullable=True)
    location: Mapped[str] = mapped_column(Geometry(geometry_type='POINT', srid=4326), nullable=True)
    estado_conservacion: Mapped[EstadoConservacionEnum] = mapped_column(SAEnum(EstadoConservacionEnum), nullable=True)
    categoria: Mapped[CategoriaSitioEnum] = mapped_column(SAEnum(CategoriaSitioEnum), nullable=True)
    anio_inauguracion: Mapped[int] = mapped_column(Integer, nullable=True)
    fecha_de_registro: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=True)
    tags: Mapped[list["Tags"]] = relationship('Tags', secondary='sitios_tags', back_populates='sitios', passive_deletes=True)

    # Relationship: un sitio tiene muchas imágenes
    imagenes: Mapped[list["Imagen"]] = relationship(back_populates="sitio", cascade="all, delete-orphan", order_by="Imagen.orden")
    
    # Relationship: un sitio tiene muchas reseñas
    reseñas: Mapped[list["Reseñas"]] = relationship('Reseñas', back_populates='sitio', cascade="all, delete-orphan")

    historial: Mapped[list['HistorialModificaciones']] = relationship(back_populates="sitio", cascade="all, delete-orphan")

    # Relación inversa N-a-N desde SitioHistorico a Usuario
    favorited_by: Mapped[list["Usuario"]] = relationship(
        "Usuario",
        secondary="usuarios_favoritos", # SQLAlchemy puede encontrar la tabla por su nombre
        back_populates="sitios_favoritos"
    )
    

    def __repr__(self):
        return f"<SitioHistorico(id={self.id}, nombre_sitio='{self.nombre_sitio}', ciudad='{self.ciudad}', provincia='{self.provincia}')>"

    @property
    def latitud(self) -> float:
        if self.location:
            point = to_shape(self.location)
            return point.y  # Latitud es la coordenada Y
        return None

    @property
    def longitud(self) -> float:
        if self.location:
            point = to_shape(self.location)
            return point.x  # Longitud es la coordenada X
        return None

    def to_dict(self, full_detail=False):
        # Calcular promedio de valoración
        reseñas_aprobadas = [r for r in self.reseñas if r.estado == ReseñaEstado.Aprobada]
        promedio = 0
        if reseñas_aprobadas:
            promedio = sum(r.clasificacion for r in reseñas_aprobadas) / len(reseñas_aprobadas)

        data = {
            "id": self.id,
            "nombre_sitio": self.nombre_sitio,
            "descripcion_breve": self.descripcion_breve,
            "ciudad": self.ciudad,
            "provincia": self.provincia,
            "latitud": self.latitud,
            "longitud": self.longitud,
            "estado_conservacion": self.estado_conservacion.name if self.estado_conservacion else None,
            "imagenes": [imagen.to_dict() for imagen in self.imagenes],
            "tags": [tag.to_dict() for tag in self.tags],
            "promedio_valoracion": promedio,
            "created_at": self.fecha_de_registro.isoformat() if self.fecha_de_registro else None
        }

        if full_detail:
            data["descripcion_completa"] = self.descripcion_completa
            data["categoria"] = self.categoria.name if self.categoria else None
            data["anio_inauguracion"] = self.anio_inauguracion
            data["fecha_de_registro"] = self.fecha_de_registro.isoformat() if self.fecha_de_registro else None
            data["visible"] = self.visible
            data["reseñas"] = [reseña.to_dict() for reseña in self.reseñas]
        
        return data