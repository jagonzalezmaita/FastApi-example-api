import enum
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from datetime import date


# ==== Modelos relacionados ====
class EmpleadoOut(BaseModel):
    id_empleado: int
    nombre: str
    apellido: str
    email: str
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)

class SedeOut(BaseModel):
    id_sede: int
    nombre_sede: str
    ciudad: str
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)

class CanalVentaOut(BaseModel):
    id_canal: int
    tipo_canal: str
    canal: str
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)


# Sin STR devuelve el valor del enum pero no siempre lo trata como str por eso debemos hacer que 
# herede de str, por lo que Pydantic y FastAPI lo tratan como string válido directamente en 
# validaciones y respuestas.
class TipoEmpresa(str, enum.Enum):
    persona = "persona"
    empresa = "empresa"

class VentaBase(BaseModel):
    fecha: date
    tipo_empresa: TipoEmpresa  # podrías usar Enum('persona','empresa')
    precio_venta: Decimal
    costo_venta: Decimal
    id_empleado: int
    id_sede: int
    id_canal: int

class VentaCreate(VentaBase):
    '''Schema para crear una Venta'''
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras

class VentaUpdate(BaseModel):
    '''Schema para actualizar parcialmente'''
    fecha: date | None = None
    tipo_empresa: TipoEmpresa | None = None
    precio_venta: Decimal | None = None
    costo_venta: Decimal | None = None
    id_empleado: int | None = None
    id_sede: int | None = None
    id_canal: int | None = None
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras

class VentaOut(VentaBase):
    '''Schema para manejar la salida de datos incluyendo id'''
    id_venta: int
    
    # Relaciones (anidados)
    empleado: EmpleadoOut
    sede: SedeOut
    canal: CanalVentaOut
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)
