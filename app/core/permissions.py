from fastapi import Depends, HTTPException
from app.services.auth_service import get_current_user
from app.core.logger import get_logger

logger = get_logger(__name__)


class PermissionChecker:
    '''
    Dependency que valida si el usuario tiene el permiso requerido.
    Uso:
        @router.get("/recurso", dependencies=[Depends(PermissionChecker("ventas", "read"))])
    '''
    def __init__(self, recurso: str, accion: str):
        self.recurso = recurso
        self.accion = accion
    
    def __call__(self, usuario=Depends(get_current_user)):
        permisos = {(p.recurso, p.accion) for p in usuario.rol.permisos}
        if (self.recurso, self.accion) not in permisos:
            logger.warning(
                "Acceso denegado usuario=%s rol=%s falta permiso=%s:%s",
                usuario.username, usuario.rol.nombre, self.recurso, self.accion
            )
            raise HTTPException(
                status_code=403,
                detail=f"No tienes permisos para {self.accion} en {self.recurso}"
            )
        
        logger.debug(
            "Permiso concedido usuario=%s rol=%s permiso=%s:%s",
            usuario.username, usuario.rol.nombre, self.recurso, self.accion
        )
        
        return usuario
