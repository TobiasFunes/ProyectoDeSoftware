from datetime import datetime
from typing import TYPE_CHECKING
from src.core.database import Base
from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship


#Hago esto para que no me aparezca HistorialModificaciones como una advertencia 
if TYPE_CHECKING:
    from src.core.board.sitios import SitioHistorico
    from src.core.models.usuario import Usuario

class HistorialModificaciones(Base):

    __tablename__ = 'historial_modificaciones'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sitio_id: Mapped[int] = mapped_column(ForeignKey('sitios_historicos.id', ondelete="CASCADE"), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuarios.id'), nullable=False)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    tipo_accion: Mapped[str] = mapped_column(String(100), nullable=False) 
    
    sitio: Mapped['SitioHistorico'] = relationship(back_populates="historial")
    usuario: Mapped['Usuario'] = relationship(back_populates="historial")


    def __repr__(self):
        return f"<HistorialModificaciones(id={self.id}, sitio_id={self.sitio_id}, usuario_id={self.usuario_id}, accion='{self.tipo_accion}')>"

 