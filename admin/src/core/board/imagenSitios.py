from datetime import datetime, timezone
from typing import TYPE_CHECKING
from src.core.database import Base
from sqlalchemy import Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from .sitios import SitioHistorico

class Imagen(Base):
    __tablename__ = "imagenes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sitio_id: Mapped[int] = mapped_column(Integer, ForeignKey("sitios_historicos.id", ondelete="CASCADE"), nullable=False)
    nombre_archivo: Mapped[str] = mapped_column(String(255), nullable=False)
    descripcion: Mapped[str] = mapped_column(String(500), nullable=True)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    es_portada: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    fecha_carga: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    orden: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sitio: Mapped["SitioHistorico"] = relationship(back_populates="imagenes")
    
    def to_dict(self):
        """Convierte la imagen a un diccionario para serialización JSON"""
        return {
            'id': self.id,
            'sitio_id': self.sitio_id,
            'nombre_archivo': self.nombre_archivo,
            'descripcion': self.descripcion,
            'url': self.url,
            'es_portada': self.es_portada,
            'orden': self.orden,
            'fecha_carga': self.fecha_carga.isoformat() if self.fecha_carga else None
        }