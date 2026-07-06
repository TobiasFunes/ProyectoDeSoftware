from datetime import datetime
from src.core.database import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped, mapped_column

from typing import TYPE_CHECKING

#Hago esto para que no me aparezca HistorialModificaciones como una advertencia 
if TYPE_CHECKING:
    from src.core.board.sitios import SitioHistorico

class TagSitio(Base):
    __tablename__ = 'sitios_tags'
    sitio_id = Column(Integer, ForeignKey('sitios_historicos.id', ondelete="CASCADE"), primary_key=True)
    tag_id = Column(Integer, ForeignKey('tags.id', ondelete="CASCADE"), primary_key=True)

class Tags(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(500), nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    sitios: Mapped[list["SitioHistorico"]] = relationship('SitioHistorico', secondary='sitios_tags', back_populates='tags', passive_deletes=True)

    def __repr__(self):
        return f"<{self.nombre}, slug={self.slug}>"

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre
        }