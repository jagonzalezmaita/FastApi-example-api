from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.db.base import Base


# Tabla intermedia rol <-> permiso (muchos a muchos)
rol_permiso = Table(
    "rol_permiso",
    Base.metadata,
    Column("id_rol", ForeignKey("rol.id_rol"), primary_key=True),
    Column("id_permiso", ForeignKey("permiso.id_permiso"), primary_key=True),
)


class Permiso(Base):
    __tablename__ = "permiso"
    
    id_permiso = Column(Integer, primary_key=True, index=True)
    recurso = Column(String(50), nullable=False)   # ej: "ventas"
    accion = Column(String(50), nullable=False)    # ej: "create"
    
    roles = relationship("Rol", secondary=rol_permiso, back_populates="permisos")
