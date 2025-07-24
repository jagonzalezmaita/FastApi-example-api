from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.permissions import PermissionChecker
from app.db.session import get_db
from app.schemas.canal_venta import CanalVentaCreate, CanalVentaOut, CanalVentaUpdate
from app.services import canal_service
from app.core.logger import get_logger

logger = get_logger(__name__)


# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para canales de ventas.
router = APIRouter(prefix="/canales", tags=["Canales"])


# GET: buscar todos los canales de ventas registrados en la DB
@router.get(
    "/", 
    response_model=list[CanalVentaOut], 
    dependencies=[Depends(PermissionChecker("canales", "read"))],
    summary="Listar canales de venta",
    description="Obtiene la lista completa de los canales de venta registrados en la base de datos.",
    responses={
        200: {"description": "Lista de canales de venta obtenida exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al listar canales de venta"}
    }
)
def listar_canales_ventas(db: Session = Depends(get_db)):
    '''
    Obtener todos los canales de venta
    '''
    logger.debug("Solicitud recibida: listar canales de venta")
    return canal_service.listar_canales_ventas(db)


# GET: buscar un canal de venta usando su id_canal
@router.get(
    "/{id_canal}", 
    response_model=CanalVentaOut,
    dependencies=[Depends(PermissionChecker("canales", "read"))],
    summary="Obtener canal de venta por su ID",
    description="Obtiene los datos del canal de venta registrado en la DB usando el ID recibido.",
    responses={
        200: {"description": "Datos del canal de venta obtenidos exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Canal de Venta no encontrado, id_canal={id_canal}"},
        500: {"description": "Error inesperado al obtener canal de venta"}
    }
)
def obtener_canales_ventas(id_canal: int, db: Session = Depends(get_db)):
    '''
    Obtener un canal de venta por su ID}
    '''
    logger.debug("Solicitud recibida: obtener canal_venta id=%d", id_canal)
    return canal_service.obtener_canal_venta(db, id_canal)


# POST: crear un nuevo canal de venta
@router.post(
    "/", 
    response_model=CanalVentaOut, 
    status_code=201,
    dependencies=[Depends(PermissionChecker("canales", "create"))],
    summary="Crea un canal de venta",
    description="Crea un canal de venta en la DB por medio de los datos recibidos en la request.",
    responses={
        201: {"description": "Canal de venta creado exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al crear canal de venta"}
    }
)
def crear_canal_venta(canal_venta: CanalVentaCreate, db: Session = Depends(get_db)):
    '''
    Crear un nuevo canal de venta
    '''
    logger.info("Creando nuevo canal de venta: %s", canal_venta.canal)
    return canal_service.crear_canal_venta(db, canal_venta)


# PUT: actualiza los datos de un canal de venta usando su id_canal
@router.put(
    "/{id_canal}", 
    response_model=CanalVentaOut,
    dependencies=[Depends(PermissionChecker("canales", "update"))],
    summary="Actualizar datos de un canal de venta por su ID",
    description=(
        "Se actualizan los datos de un canal de venta registrado en la DB "
        "por medio del ID recibido."
    ),
    responses={
        200: {"description": "Datos del canal de venta actualizados exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Canal de Venta no encontrado, id_canal={id_canal}"},
        500: {"description": "Error inesperado al actualizar canal de venta"}
    }
)
def actualizar_canal_venta(
    id_canal: int, 
    canal_venta_data: CanalVentaUpdate, 
    db: Session = Depends(get_db)
):
    '''
    Actualizar canal de venta por ID
    '''
    logger.info("Actualizando canal_venta id=%d", id_canal)
    return canal_service.actualizar_canal_venta(db, id_canal, canal_venta_data)


# DELETE: elimina un canal de venta usando su id_canal
@router.delete(
    "/{id_canal}",
    status_code=204,
    dependencies=[Depends(PermissionChecker("canales", "delete"))],
    summary="Eliminar un canal de venta por su ID",
    description=
        "Se elimina un canal de venta registrado en la DB por medio del ID recibido "
        "si no tiene ventas registradas.",
    responses={
        204: {"description": "Datos del canal de venta eliminados exitosamente"},
        400: {"description": (
            "No se puede eliminar el canal de venta, tiene ventas registradas,"
            " id_empleado={id_empleado}"
            )
        },          
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Canal de Venta no encontrado, id_canal={id_canal}"},
        500: {"description": "Error inesperado al eliminar canal de venta"}
    }
)
def eliminar_canal_venta(id_canal: int, db: Session = Depends(get_db)):
    '''
    Eliminar canal de venta por ID
    '''
    logger.warning("Solicitud de eliminación de canal_venta id=%d", id_canal)
    return canal_service.eliminar_canal_venta(db, id_canal)