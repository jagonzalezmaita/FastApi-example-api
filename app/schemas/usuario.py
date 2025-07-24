from pydantic import BaseModel, ConfigDict, EmailStr
from app.schemas.rol import RolOut
from app.schemas.empleado import EmpleadoOut


class UsuarioBase(BaseModel):
    username: str
    email: EmailStr


class UsuarioCreate(UsuarioBase):
    '''Schema para crear un Usuario'''
    password: str
    id_rol: int
    model_config = ConfigDict(extra="forbid")


class UsuarioUpdate(BaseModel):
    '''Schema para actualizar parcialmente un Usuario'''
    username: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    id_rol: int | None = None
    model_config = ConfigDict(extra="forbid")


class UsuarioOut(UsuarioBase):
    '''Schema para respuesta de Usuario'''
    id_usuario: int
    empleado: EmpleadoOut
    rol: RolOut    
    model_config = ConfigDict(from_attributes=True)
