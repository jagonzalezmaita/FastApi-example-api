from pydantic import BaseModel, ConfigDict


class PermisoBase(BaseModel):
    recurso: str
    accion: str


class PermisoCreate(PermisoBase):
    '''Schema para crear un Permiso'''
    model_config = ConfigDict(extra="forbid")


class PermisoOut(PermisoBase):
    '''Schema para respuesta de Permiso'''
    id_permiso: int
    model_config = ConfigDict(from_attributes=True)