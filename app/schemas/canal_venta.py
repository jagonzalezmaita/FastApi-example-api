import enum
from pydantic import BaseModel, ConfigDict

# Sin STR devuelve el valor del enum pero no siempre lo trata como str por eso debemos hacer que 
# herede de str, por lo que Pydantic y FastAPI lo tratan como string válido directamente en 
# validaciones y respuestas.
class TipoCanal(str, enum.Enum):
    publicidad = "publicidad"
    referido = "referido"
    otro = "otro"
    
class CanalVentaBase(BaseModel):
    tipo_canal: TipoCanal
    canal: str

class CanalVentaCreate(CanalVentaBase):
    '''Schema para crear una Sede'''
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras


class CanalVentaUpdate(BaseModel):
    '''Schema para actualizar parcialmente'''
    tipo_canal: TipoCanal | None = None
    canal: str | None = None
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras
    
class CanalVentaOut(CanalVentaBase):
    '''Schema para manejar la salida de datos incluyendo id'''
    id_canal: int
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)

