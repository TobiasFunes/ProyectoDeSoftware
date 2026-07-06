from sqlalchemy import Integer, String, Boolean, ForeignKey, DateTime, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import TYPE_CHECKING, List
from ..database import Base

if TYPE_CHECKING:
    from src.core.models.permisos import Rol
    from src.core.board.historial import HistorialModificaciones
    from src.core.board.reseñas import Reseñas
    from src.core.board.sitios import SitioHistorico


# Tabla de asociación N-N entre usuarios y sitios históricos
usuarios_favoritos_tabla = Table(
    "usuarios_favoritos",
    Base.metadata,
    Column("usuario_id", Integer, ForeignKey("usuarios.id"), primary_key=True),
    Column("sitio_historico_id", Integer, ForeignKey("sitios_historicos.id"), primary_key=True),
)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    apellido: Mapped[str] = mapped_column(String(50), nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    bloqueado: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rol_id: Mapped[int] = mapped_column(Integer, ForeignKey("roles.id"))

    rol: Mapped["Rol"] = relationship(back_populates="usuarios")
    historial: Mapped[List["HistorialModificaciones"]] = relationship(back_populates="usuario")
    reseñas: Mapped[List["Reseñas"]] = relationship(back_populates="usuario")

    # Relación N-a-N con SitioHistorico a través de la tabla de asociación
    sitios_favoritos: Mapped[List["SitioHistorico"]] = relationship(
        "SitioHistorico",
        secondary=usuarios_favoritos_tabla,
        back_populates="favorited_by"
    )
    
    def __repr__(self):
        return f"<Usuario {self.email}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "nombre": self.nombre,
            "apellido": self.apellido,
            "activo": self.activo,
            "fecha_creacion": self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            "bloqueado": self.bloqueado,
            "rol": self.rol.nombre if self.rol else None
        }
