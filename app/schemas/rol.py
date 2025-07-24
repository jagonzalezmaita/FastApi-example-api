from pydantic import BaseModel, ConfigDict
from app.schemas.permiso import PermisoOut


class RolBase(BaseModel):
    nombre: str


class RolCreate(RolBase):
    '''Schema para crear un Rol'''
    model_config = ConfigDict(extra="forbid")


class RolOut(RolBase):
    '''Schema para respuesta de Rol'''
    id_rol: int
    permisos: list[PermisoOut] = []
    model_config = ConfigDict(from_attributes=True)