from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class Usuario(Base):
    __tablename__ = "usuario"
    
    id_usuario = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    
    id_rol = Column(Integer, ForeignKey("rol.id_rol"), nullable=False)
    # back_populates establece relación bidireccional
    rol = relationship("Rol", back_populates="usuarios")
    
    # NUEVO: Relación obligatoria con empleado. 
    # nullable=False → cada usuario debe tener un empleado asociado.
    # unique=True → asegura que solo puede haber un usuario por empleado (1 a 1).
    id_empleado = Column(Integer, ForeignKey("empleado.id_empleado"), nullable=False, unique=True)
    empleado = relationship("Empleado", back_populates="usuario")
