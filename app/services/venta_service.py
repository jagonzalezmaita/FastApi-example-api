from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.models.venta import Venta
from app.models.empleado import Empleado
from app.models.sede import Sede
from app.models.canal_venta import CanalVenta
from app.schemas.venta import VentaCreate
from app.core.logger import get_logger

# Logger para este módulo
logger = get_logger(__name__)


def listar_ventas(db: Session):
    """
    Retorna el listado de todas las ventas registradas en la tabla venta.
    """
    logger.debug("Consultando todas las ventas")
    try:
        # Con joinedload SQLAlchemy hace un JOIN y solo se hace una query que devuelve 
        # ventas + empleados + sede + canal. En caso de usar db.query(Venta).all() SQLAlchemy hace 
        # lazy loading en relationship() lo que genera una nueva query por cada relación.
        ventas = db.query(Venta).options(
            joinedload(Venta.empleado),
            joinedload(Venta.sede),
            joinedload(Venta.canal)
        ).all()
        logger.info("Se obtuvieron %d ventas", len(ventas))
        return ventas
    except SQLAlchemyError as e:
        logger.error("Error al listar ventas: %s", e)
        raise HTTPException(status_code=500, detail="Error inesperado al listar ventas")
    except Exception:
        logger.exception("Error inesperado al listar ventas")
        raise HTTPException(status_code=500, detail="Error inesperado al listar ventas")


def obtener_venta(db: Session, id_venta: int):
    """
    Retorna la venta correspondiente al id_venta.
    """
    logger.debug("Buscando venta con id_venta=%d", id_venta)
    try:
        # Con joinedload SQLAlchemy hace un JOIN y solo se hace una query que devuelve 
        # ventas + empleados + sede + canal. En caso de usar db.query(Venta).all() SQLAlchemy hace 
        # lazy loading en relationship() lo que genera una nueva query por cada relación.
        venta = db.query(Venta).options(
            joinedload(Venta.empleado),
            joinedload(Venta.sede),
            joinedload(Venta.canal)
        ).filter(Venta.id_venta == id_venta).first()
        if not venta:
            logger.warning("Venta no encontrada, id_venta=%d", id_venta)
            raise HTTPException(
                status_code=404, 
                detail=f"Venta no encontrada, id_venta={id_venta}"
                )
        logger.info("Venta encontrada: id_venta=%d", id_venta)
        return venta
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error("Error al obtener venta id=%d: %s", id_venta, e)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener venta")
    except Exception:
        logger.exception("Error inesperado al obtener venta id=%d", id_venta)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener venta")


def crear_venta(db: Session, venta: VentaCreate):
    """
    Crea un registro de venta en la base de datos.
    Valida que el id_empleado, id_sede e id_canal existan antes de crear la venta.
    """
    logger.debug("Creando venta con datos: %s", venta.model_dump())
    try:
        errores = []
        
        if not db.query(Empleado).filter(Empleado.id_empleado == venta.id_empleado).first():
            errores.append(f"No existe id_empleado={venta.id_empleado}")
        
        if not db.query(Sede).filter(Sede.id_sede == venta.id_sede).first():
            errores.append(f"No existe id_sede={venta.id_sede}")
        
        if not db.query(CanalVenta).filter(CanalVenta.id_canal == venta.id_canal).first():
            errores.append(f"No existe id_canal={venta.id_canal}")
        
        if errores:
            logger.warning("Error al validar venta: %s", errores)
            raise HTTPException(status_code=400, detail={"errores": errores})
        
        nueva_venta = Venta(**venta.model_dump())
        db.add(nueva_venta)
        db.commit()
        #db.refresh(nueva_venta)    # solo trae los campos de la tabla venta no las relaciones
        # se optimiza para traer la venta completa con relaciones cargadas en una sola query
        nueva_venta = (
            db.query(Venta)
            .options(
                joinedload(Venta.empleado),
                joinedload(Venta.sede),
                joinedload(Venta.canal)
            )
            .filter(Venta.id_venta == nueva_venta.id_venta)
            .first()
        )
        logger.info("Venta creada con id_venta=%d", nueva_venta.id_venta)
        return nueva_venta
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al crear venta: %s", e)
        raise HTTPException(status_code=500, detail="Error inesperado al crear venta")
    except Exception:
        db.rollback()
        logger.exception("Error inesperado al crear venta")
        raise HTTPException(status_code=500, detail="Error inesperado al crear venta")