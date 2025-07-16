from sqlalchemy import Column, Integer, String
from app.db.base import Base

class Sede(Base):
    __tablename__ = "sede"
    
    id_sede = Column(Integer, primary_key=True, index=True)
    nombre_sede = Column(String(100), nullable=False)
    direccion = Column(String(200), nullable=False)
    ciudad = Column(String(100), nullable=False)
