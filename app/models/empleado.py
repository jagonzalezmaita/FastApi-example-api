from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base

class Empleado(Base):
    __tablename__ = "empleado"
    
    id_empleado = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    direccion = Column(String(200))
    ciudad = Column(String(100))
    email = Column(String(200), unique=True, nullable=False)
    
    # Relación opcional a usuario al no declarar ForeignKey.
    # uselist=False indica que la relación es uno a uno (0 o 1 usuario por empleado).
    usuario = relationship("Usuario", back_populates="empleado", uselist=False)