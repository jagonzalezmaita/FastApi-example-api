from pydantic import BaseModel, ConfigDict

class SedeBase(BaseModel):
    nombre_sede: str
    direccion: str
    ciudad: str

class SedeCreate(SedeBase):
    '''Schema para crear una Sede'''
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras


class SedeUpdate(BaseModel):
    '''Schema para actualizar parcialmente'''
    nombre_sede: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras
    
class SedeOut(SedeBase):
    '''Schema para manejar la salida de datos incluyendo id'''
    id_sede: int
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)
