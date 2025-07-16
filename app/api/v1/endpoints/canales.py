from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.canal_venta import CanalVentaCreate, CanalVentaOut, CanalVentaUpdate
from app.services import canal_service
from app.core.logger import get_logger

logger = get_logger(__name__)


# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para canales de ventas.
router = APIRouter(prefix="/canales", tags=["Canales"])


# GET: buscar todos los canales de ventas registrados en la DB
@router.get("/", response_model=list[CanalVentaOut])
def listar_canales_ventas(db: Session = Depends(get_db)):
    '''
    Obtener todos los canales de venta
    '''
    logger.debug("Solicitud recibida: listar canales de venta")
    return canal_service.listar_canales_ventas(db)


# GET: buscar un canal de venta usando su id_canal
@router.get("/{id_canal}", response_model=CanalVentaOut)
def obtener_canales_ventas(id_canal: int, db: Session = Depends(get_db)):
    '''
    Obtener un canal de venta por su ID}
    '''
    logger.debug("Solicitud recibida: obtener canal_venta id=%d", id_canal)
    return canal_service.obtener_canal_venta(db, id_canal)


# POST: crear un nuevo canal de venta
@router.post("/", response_model=CanalVentaOut, status_code=201)
def crear_canal_venta(canal_venta: CanalVentaCreate, db: Session = Depends(get_db)):
    '''
    Crear un nuevo canal de venta
    '''
    logger.info("Creando nuevo canal de venta: %s", canal_venta.canal)
    return canal_service.crear_canal_venta(db, canal_venta)


# PUT: actualiza los datos de un canal de venta usando su id_canal
@router.put("/{id_canal}", response_model=CanalVentaOut)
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
@router.delete("/{id_canal}", status_code=204)
def eliminar_canal_venta(id_canal: int, db: Session = Depends(get_db)):
    '''
    Eliminar canal de venta por ID
    '''
    logger.warning("Solicitud de eliminación de canal_venta id=%d", id_canal)
    return canal_service.eliminar_canal_venta(db, id_canal)