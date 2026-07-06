from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from ..database import Base

class RolPermiso(Base):
    __tablename__ = 'roles_permisos'
    rol_id: Mapped[int] = mapped_column(Integer, ForeignKey('roles.id'), primary_key=True)
    permiso_id: Mapped[int] = mapped_column(Integer, ForeignKey('permisos.id'), primary_key=True)

class Rol(Base):
    __tablename__ = 'roles'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(String(200), nullable=True)

    permisos: Mapped[List["Permiso"]] = relationship(secondary='roles_permisos', back_populates='roles')
    usuarios: Mapped[List["Usuario"]] = relationship(back_populates="rol")

    def __repr__(self):
        return f"<Rol {self.nombre}>"

class Permiso(Base):
    __tablename__ = 'permisos'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(String(200), nullable=True)

    roles: Mapped[List["Rol"]] = relationship(secondary='roles_permisos', back_populates='permisos')
