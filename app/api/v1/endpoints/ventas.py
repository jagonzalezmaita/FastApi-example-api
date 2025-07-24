from fastapi import APIRouter, Depends
from app.core.permissions import PermissionChecker
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.venta import VentaOut, VentaCreate
from app.services import venta_service
from app.core.logger import get_logger

logger = get_logger(__name__)


# Este router define las rutas CRUD (GET, POST) para ventas.
router = APIRouter(prefix="/ventas", tags=["Ventas"])

# GET: buscar todas las ventas registradas en la DB
@router.get(
    "/", 
    response_model=list[VentaOut],
    dependencies=[Depends(PermissionChecker("ventas", "read"))],
    summary="Listar ventas",
    description="Obtiene la lista completa de ventas registrados en la base de datos.",
    responses={
        200: {"description": "Lista de venta obtenida exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al listar ventas"}
    }
)
def listar_ventas(db: Session = Depends(get_db)):
    '''Obtener todas las ventas'''
    logger.debug("Solicitud recibida: listar ventas")
    return venta_service.listar_ventas(db)


# GET: buscar una venta usando su id_venta
@router.get(
    "/{id_venta}", 
    response_model=VentaOut,
    dependencies=[Depends(PermissionChecker("ventas", "read"))],
    summary="Obtener venta por su ID",
    description="Obtiene los datos de venta registrados en la DB por medio del ID recibido.",
    responses={
        200: {"description": "Datos de venta obtenidos exitosamente"},
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        404: {"description": "Venta no encontrada, id_venta={id_venta}"},
        500: {"description": "Error inesperado al obtener venta"}
    }
)
def obtener_venta(id_venta: int, db: Session = Depends(get_db)):
    '''Obtener venta por ID'''
    logger.debug("Solicitud recibida: obtener venta id=%d", id_venta)
    return venta_service.obtener_venta(db, id_venta)


# POST: crear una nueva venta
@router.post(
    "/", 
    response_model=VentaOut, 
    status_code=201,
    dependencies=[Depends(PermissionChecker("ventas", "create"))],
    summary="Crea una venta",
    description="Crea una venta en la DB por medio de los datos recibidos en la request.",
    responses={
        201: {"description": "Venta creada exitosamente"},
        400: {"description": (
                "errores:\n"
                "No existe id_empleado={venta.id_empleado}\n"
                "No existe id_sede={venta.id_sede}\n"
                "No existe id_canal={venta.id_canal}"
            )
        },
        401: {"description": "Token inválido"},
        403: {"description": "No tienes permisos para {self.accion} en {self.recurso}"},
        500: {"description": "Error inesperado al crear venta"}
    }
)
def crear_venta(venta: VentaCreate, db: Session = Depends(get_db)):
    '''Crear nueva venta'''
    logger.info("Creando nueva venta: fecha=%s precio=%.2f ...", venta.fecha, venta.precio_venta)
    return venta_service.crear_venta(db, venta)