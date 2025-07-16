import enum
from sqlalchemy import Column, Integer, String, Enum
from app.db.base import Base

class TipoCanal(enum.Enum):
    publicidad = "publicidad"
    referido = "referido"
    otro = "otro"

class CanalVenta(Base):
    __tablename__ = "canal_venta"
    
    id_canal = Column(Integer, primary_key=True, index=True)
    tipo_canal = Column(Enum(TipoCanal), nullable=False)
    canal = Column(String(100), nullable=False)
