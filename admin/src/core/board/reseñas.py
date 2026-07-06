from __future__ import annotations
from datetime import datetime
from src.core.board.enums import ReseñaEstado
from src.core.database import Base
from sqlalchemy import Integer, String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship, Mapped, mapped_column
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.board.sitios import SitioHistorico
    from src.core.models.usuario import Usuario

class Reseñas(Base):
    __tablename__ = "reseñas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    clasificacion: Mapped[int] = mapped_column(Integer, nullable=False)
    contenido: Mapped[str] = mapped_column(String(500), nullable=False)
    estado: Mapped[ReseñaEstado] = mapped_column(SAEnum(ReseñaEstado), nullable=False, default=ReseñaEstado.Pendiente)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    motivo_rechazo: Mapped[str] = mapped_column(String(200), nullable=True)
    
    # Foreign Keys
    sitio_id: Mapped[int] = mapped_column(Integer, ForeignKey('sitios_historicos.id', ondelete='CASCADE'), nullable=False)
    usuario_id: Mapped[int] = mapped_column(Integer, ForeignKey('usuarios.id', ondelete='CASCADE'), nullable=False)
    
    # Relationships
    sitio: Mapped["SitioHistorico"] = relationship('SitioHistorico', back_populates='reseñas')
    usuario: Mapped["Usuario"] = relationship('Usuario', back_populates='reseñas')

    def __repr__(self):
        return f"<Reseña(id={self.id}, usuario='{self.usuario}', clasificacion={self.clasificacion}, estado={self.estado})>"

    def to_dict(self, include_sitio=False, include_usuario=True):
        data = {
            "id": self.id,
            "clasificacion": self.clasificacion,
            "contenido": self.contenido,
            "estado": self.estado.name if self.estado else None,
            "fecha_creacion": self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            "motivo_rechazo": self.motivo_rechazo,
            "sitio_id": self.sitio_id,
            "usuario_id": self.usuario_id
        }
        
        # Incluir información del usuario
        if include_usuario and self.usuario:
            data["usuario"] = {
                "id": self.usuario.id,
                "email": self.usuario.email,
                "nombre": self.usuario.nombre,
                "apellido": self.usuario.apellido
            }
        
        # Evitar referencias circulares
        if include_sitio and self.sitio:
            data["sitio"] = {
                "id": self.sitio.id,
                "nombre_sitio": self.sitio.nombre_sitio
            }
        return data