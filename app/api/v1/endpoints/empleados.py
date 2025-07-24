from fastapi import APIRouter, Depends
from app.core.permissions import PermissionChecker
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.empleado import EmpleadoOut, EmpleadoCreate, EmpleadoUpdate
from app.services import empleado_service
from app.core.logger import get_logger

logger = get_logger(__name__)


# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para empleados.
router = APIRouter(prefix="/empleados", tags=["Empleados"])

# GET: buscar todos los empleados registrados en la DB
@router.get(
    "/",
    response_model=list[EmpleadoOut],
    dependencies=[Depends(PermissionChecker("empleados", "read"))],
    summary="Listar empleados",
    description="Obtiene la lista completa de empleados registrados en la base de datos.",
    responses={
        200: {"description": "Lista de empleados obtenida exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al listar empleados"}
    }
)
def listar_empleados(db: Session = Depends(get_db)):
    '''Obtener todos los empleados'''
    logger.debug("Solicitud recibida: listar empleados")
    return empleado_service.listar_empleados(db)


# GET: buscar un empleado usando su id_empleado
@router.get(
    "/{id_empleado}", 
    response_model=EmpleadoOut,
    dependencies=[Depends(PermissionChecker("empleados", "read"))],
    summary="Obtener empleados por su ID",
    description="Obtiene los datos del empleado registrado en la DB por medio del ID recibido.",
    responses={
        200: {"description": "Datos del empleado obtenidos exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Empleado no encontrado, id_empleado={id_empleado}"},
        500: {"description": "Error inesperado al obtener empleado"}
    }
)
def obtener_empleado(id_empleado: int, db: Session = Depends(get_db)):
    '''Obtener un empleado por ID'''
    logger.debug("Solicitud recibida: obtener empleado id=%d", id_empleado)
    return empleado_service.obtener_empleado(db, id_empleado)


# POST: crear un nuevo empleado
@router.post(
    "/", 
    response_model=EmpleadoOut, 
    status_code=201,
    dependencies=[Depends(PermissionChecker("empleados", "create"))],
    summary="Crea un empleado",
    description="Crea un empleado en la DB por medio de los datos recibidos en la request.",
    responses={
        201: {"description": "Empleado creado exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al crear empleado"}
    }
)
def crear_empleado(empleado: EmpleadoCreate, db: Session = Depends(get_db)):
    '''Crear nuevo empleado'''
    logger.info("Creando nuevo empleado: %s %s", empleado.nombre, empleado.apellido)
    return empleado_service.crear_empleado(db, empleado)


# PUT: actualiza los datos de un empleado usando su id_empleado
@router.put(
    "/{id_empleado}", 
    response_model=EmpleadoOut,
    dependencies=[Depends(PermissionChecker("empleados", "update"))],
    summary="Actualizar datos de un empleado por su ID",
    description="Se actualizan los datos del empleado registrado en la DB por medio del ID recibido.",
    responses={
        200: {"description": "Datos del empleado actualizados exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Empleado no encontrado, id_empleado={id_empleado}"},
        500: {"description": "Error inesperado al actualizar empleado"}
    }
)
def actualizar_empleado(
    id_empleado: int, 
    empleado_data: EmpleadoUpdate, 
    db: Session = Depends(get_db)
    ):
    '''Actualizar empleado por ID'''
    logger.info("Actualizando empleado id=%d", id_empleado)
    return empleado_service.actualizar_empleado(db, id_empleado, empleado_data)

# DELETE: elimina un empleado usando su id_empleado
@router.delete(
    "/{id_empleado}",
    status_code=204,
    dependencies=[Depends(PermissionChecker("empleados", "delete"))],
    summary="Eliminar un empleado por su ID",
    description=
        "Se elimina un empleado registrado en la DB por medio del ID recibido "
        "si no tiene ventas registradas.",
    responses={
        204: {"description": "Datos del empleado eliminados exitosamente"},
        400: {"description": (
            "No se puede eliminar el empleado, tiene ventas registradas,"
            " id_empleado={id_empleado}"
            )
        },          
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Empleado no encontrado, id_empleado={id_empleado}"},
        500: {"description": "Error inesperado al eliminar empleado"}
    }
    )
def eliminar_empleado(id_empleado: int, db: Session = Depends(get_db)):
    '''Eliminar empleado por ID'''
    logger.warning("Solicitud de eliminación de empleado id=%d", id_empleado)
    return empleado_service.eliminar_empleado(db, id_empleado)