from fastapi import APIRouter, Depends
from app.core.permissions import PermissionChecker
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.sede import SedeCreate, SedeOut, SedeUpdate
from app.services import sede_service
from app.core.logger import get_logger

logger = get_logger(__name__)


# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para sedes.
router = APIRouter(prefix="/sedes", tags=["Sedes"])

# GET: buscar todas las sedes registradas en la DB
@router.get(
    "/", 
    response_model=list[SedeOut],
    dependencies=[Depends(PermissionChecker("sedes", "read"))],
    summary="Listar sedes",
    description="Obtiene la lista completa de sedes registrados en la base de datos.",
    responses={
        200: {"description": "Lista de sedes obtenida exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al listar sedes"}
    }
)
def listar_sedes(db: Session = Depends(get_db)):
    '''Obtener todas las sedes'''
    logger.debug("Solicitud recibida: listar sedes")
    return sede_service.listar_sedes(db)


# GET: buscar una sede usando su id_sede
@router.get(
    "/{id_sede}", 
    response_model=SedeOut,
    dependencies=[Depends(PermissionChecker("sedes", "read"))],
    summary="Obtener sede por su ID",
    description="Obtiene los datos de la sede registrada en la DB por medio del ID recibido.",
    responses={
        200: {"description": "Datos de la sede obtenidos exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Sede no encontrada, id_sede={id_sede}"},
        500: {"description": "Error inesperado al obtener sede"}
    }
)
def obtener_sede(id_sede: int, db: Session = Depends(get_db)):
    '''Obtener sede por ID'''
    logger.debug("Solicitud recibida: obtener sede id=%d", id_sede)
    return sede_service.obtener_sede(db, id_sede)


# POST: crear una nueva sede
@router.post(
    "/", 
    response_model=SedeOut, 
    status_code=201,
    dependencies=[Depends(PermissionChecker("sedes", "create"))],
    summary="Crea una sede",
    description="Crea una sede en la DB por medio de los datos recibidos en la request.",
    responses={
        201: {"description": "Sede creada exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al crear sede"}
    }
)
def crear_sede(sede: SedeCreate, db: Session = Depends(get_db)):
    '''Crear nueva sede'''
    logger.info("Creando nueva sede: %s", sede.nombre_sede)
    return sede_service.crear_sede(db, sede)


# PUT: actualiza los datos de una sede usando su id_sede
@router.put(
    "/{id_sede}",
    response_model=SedeOut,
    dependencies=[Depends(PermissionChecker("sedes", "update"))],
    summary="Actualizar datos de una sede por su ID",
    description="Se actualizan los datos de la sede registrada en la DB por medio del ID recibido.",
    responses={
        200: {"description": "Datos de la sede actualizados exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Sede no encontrada, id_sede={id_sede}"},
        500: {"description": "Error inesperado al actualizar sede"}
    }
)
def actualizar_sede(id_sede: int, sede_data: SedeUpdate, db: Session = Depends(get_db)):
    '''Actualizar sede por ID'''
    logger.info("Actualizando sede id=%d", id_sede)
    return sede_service.actualizar_sede(db, id_sede, sede_data)


# DELETE: elimina una sede usando su id_sede
@router.delete(
    "/{id_sede}", 
    status_code=204,
    dependencies=[Depends(PermissionChecker("sedes", "delete"))],
    summary="Eliminar un empleado por su ID",
    description=
        "Se elimina una sede registrada en la DB por medio del ID recibido "
        "si no tiene ventas registradas.",
    responses={
        204: {"description": "Datos de la sede eliminados exitosamente"},
        400: {"description": (
            "No se puede eliminar la sede, tiene ventas registradas,"
            " id_empleado={id_empleado}"
            )
        },          
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Sede no encontrada, id_sede={id_sede}"},
        500: {"description": "Error inesperado al eliminar sede"}
    }
)
def eliminar_sede(id_sede: int, db: Session = Depends(get_db)):
    '''Eliminar sede por ID'''
    logger.warning("Solicitud de eliminación de sede id=%d", id_sede)
    return sede_service.eliminar_sede(db, id_sede)