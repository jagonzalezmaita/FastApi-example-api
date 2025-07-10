from pydantic import BaseModel, ConfigDict, EmailStr

class EmpleadoBase(BaseModel):
    nombre: str
    apellido: str
    direccion: str | None = None
    ciudad: str | None = None
    email: EmailStr

class EmpleadoCreate(EmpleadoBase):
    '''Schema para crear un empleado'''
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras


class EmpleadoUpdate(BaseModel):
    '''Schema para actualizar parcialmente'''
    nombre: str | None = None
    apellido: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    email: EmailStr | None = None
    model_config = ConfigDict(extra="forbid")  # no permitir clave:valor extras
    
class EmpleadoOut(EmpleadoBase):
    '''Schema para manejar la salida de datos incluyendo id'''
    id_empleado: int
    # permite que Pydantic v2 convierta objetos SQLAlchemy → JSON automáticamente.
    model_config = ConfigDict(from_attributes=True)
