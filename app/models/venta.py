import enum
from sqlalchemy import Column, Integer, Date, Numeric, Enum, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class TipoEmpresa(enum.Enum):
    persona = "persona"
    empresa = "empresa"

class Venta(Base):
    __tablename__ = "venta"
    
    id_venta = Column(Integer, primary_key=True, index=True)
    fecha = Column(Date, nullable=False)
    tipo_empresa = Column(Enum(TipoEmpresa), nullable=False)
    precio_venta = Column(Numeric(10,2), nullable=False)
    costo_venta = Column(Numeric(10,2), nullable=False)
    
    id_empleado = Column(Integer, ForeignKey("empleado.id_empleado"), nullable=False)
    id_sede = Column(Integer, ForeignKey("sede.id_sede"), nullable=False)
    id_canal = Column(Integer, ForeignKey("canal_venta.id_canal"), nullable=False)
    
    # Relaciones ORM. Conecta objetos Python a partir de las FK declaradas con ForeignKey.
    # Al consultas una Venta, puese puede acceder al objeto relacionado sin hacer otra query manual.
    # Por ej: venta.empleado.nombre <- Accede al empleado de la venta
    empleado = relationship("Empleado")
    sede = relationship("Sede")
    canal = relationship("CanalVenta")
