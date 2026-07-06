from datetime import datetime
from src.core.database import Base
from src.core.board.enums import FlagEstado
from sqlalchemy import Integer, String, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column

class AdminFlag(Base):
    __tablename__ = "admin_flags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(String(500), nullable=True)
    estado: Mapped[FlagEstado] = mapped_column(SAEnum(FlagEstado), nullable=False, default=FlagEstado.OFF)
    mensaje_mantenimiento: Mapped[str] = mapped_column(String(500), nullable=True)
    ultima_modificacion_usuario: Mapped[str] = mapped_column(String(100), nullable=True)
    ultima_modificacion_fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<AdminFlag(nombre={self.nombre}, estado={self.estado}, mensaje_mantenimiento={self.mensaje_mantenimiento}, ultima_modificacion_usuario={self.ultima_modificacion_usuario}, ultima_modificacion_fecha={self.ultima_modificacion_fecha})>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "estado": self.estado.name if self.estado else None,
            "mensaje_mantenimiento": self.mensaje_mantenimiento,
            "ultima_modificacion_usuario": self.ultima_modificacion_usuario,
            "ultima_modificacion_fecha": self.ultima_modificacion_fecha,
        }