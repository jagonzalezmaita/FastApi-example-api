from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.models.sede import Sede
from app.models.venta import Venta
from app.schemas.sede import SedeCreate, SedeUpdate
from app.core.logger import get_logger

# Logger para este módulo
logger = get_logger(__name__)


def listar_sedes(db: Session) -> list[Sede]:
    """
    Retorna el listado de todas las sedes registradas en la tabla sede.
    """
    logger.debug("Consultando todas las sedes")
    try:
        sedes = db.query(Sede).all()
        logger.info("Se obtuvieron %d sedes", len(sedes))
        return sedes
    except SQLAlchemyError as e:
        logger.error("Error al listar sedes: %s", e)
        raise HTTPException(status_code=500, detail="Error inesperado al listar sedes")
    except Exception:
        logger.exception("Error inesperado al listar sedes")
        raise HTTPException(status_code=500, detail="Error inesperado al listar sedes")



def obtener_sede(db: Session, id_sede: int) -> Sede:
    """
    Retorna la sede correspondiente al id_sede.
    """
    logger.debug("Buscando sede con id_sede=%d", id_sede)
    try:
        sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
        if not sede:
            logger.warning("Sede no encontrada, id_sede=%d", id_sede)
            raise HTTPException(
                status_code=404,
                detail=f"Sede no encontrada, id_sede={id_sede}"
                )
        logger.info("Sede encontrada: id_sede=%d", id_sede)
        return sede
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error("Error al obtener sede id=%d: %s", id_sede, e)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener sede")
    except Exception:
        logger.exception("Error inesperado al obtener sede id=%d", id_sede)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener sede")


def crear_sede(db: Session, sede: SedeCreate) -> Sede:
    """
    Crea una nueva sede en la base de datos.
    """
    logger.debug("Creando sede con datos: %s", sede.model_dump())
    try:
        nueva_sede = Sede(**sede.model_dump())
        db.add(nueva_sede)
        db.commit()
        db.refresh(nueva_sede)
        logger.info("Sede creada con id_sede=%d", nueva_sede.id_sede)
        return nueva_sede
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al crear sede: %s", e)
        raise HTTPException(status_code=500, detail="Error inesperado al crear sede")
    except Exception:
        db.rollback()
        logger.exception("Error inesperado al crear sede")
        raise HTTPException(status_code=500, detail="Error inesperado al crear sede")


def actualizar_sede(db: Session, id_sede: int, sede_data: SedeUpdate) -> Sede:
    """
    Actualiza los datos de la sede con el id_sede especificado.
    """
    logger.debug("Actualizando sede con id_sede=%d, datos=%s", id_sede, sede_data.model_dump())
    try:
        sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
        if not sede:
            logger.warning("Intento de actualizar sede inexistente, id_sede=%d", id_sede)
            raise HTTPException(
                status_code=404, 
                detail=f"Sede no encontrada, id_sede={id_sede}"
                )
        
        for key, value in sede_data.model_dump(exclude_unset=True).items():
            setattr(sede, key, value)
        
        db.commit()
        db.refresh(sede)
        logger.info("Sede actualizada correctamente, id_sede=%d", id_sede)
        return sede
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al actualizar sede id=%d: %s", id_sede, e)
        raise HTTPException(status_code=500, detail="Error inesperado al actualizar sede")
    except Exception:
        db.rollback()
        logger.exception("Error inesperado al actualizar sede id=%d", id_sede)
        raise HTTPException(status_code=500, detail="Error inesperado al actualizar sede")


def eliminar_sede(db: Session, id_sede: int) -> None:
    """
    Elimina una sede si no tiene ventas asociadas.
    """
    logger.debug("Intentando eliminar sede id_sede=%d", id_sede)
    try:
        sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
        if not sede:
            logger.warning("Intento de eliminar sede inexistente, id_sede=%d", id_sede)
            raise HTTPException(
                status_code=404, 
                detail=f"Sede no encontrada, id_sede={id_sede}"
                )
        
        ventas = db.query(Venta).filter(Venta.id_sede == id_sede).all()
        if ventas:
            lista_ids = [venta.id_venta for venta in ventas]
            logger.warning(
                "No se puede eliminar sede id_sede=%d, tiene %d ventas asociadas", 
                id_sede, len(ventas)
            )
            raise HTTPException(
                status_code=400,
                detail={
                    "error": (
                        f"No se puede eliminar la sede porque tiene ventas registradas,"
                        f" id_sede: {id_sede}"
                    ),
                    "ventas": lista_ids
                }
            )
        
        db.delete(sede)
        db.commit()
        logger.info("Sede eliminada correctamente, id_sede=%d", id_sede)
        return None
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al eliminar sede id=%d: %s", id_sede, e)
        raise HTTPException(status_code=500, detail="Error inesperado al eliminar sede")
    except Exception:
        db.rollback()
        logger.exception("Error inesperado al eliminar sede id=%d", id_sede)
        raise HTTPException(status_code=500, detail="Error inesperado al eliminar sede")