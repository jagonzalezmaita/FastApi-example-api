from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.models.canal_venta import CanalVenta
from app.models.venta import Venta
from app.schemas.canal_venta import CanalVentaCreate, CanalVentaCreate
from app.core.logger import get_logger

# Logger para este módulo
logger = get_logger(__name__)


def listar_canales_ventas(db: Session) -> list[CanalVenta]:
    """
    Retorna el listado de todos los canales de ventas registrados en la tabla canal_venta.
    """
    logger.debug("Consultando todos los canales de venta")
    try:
        canales = db.query(CanalVenta).all()
        logger.info("Se obtuvieron %d canales de venta",len(canales))
        return canales
    except SQLAlchemyError as e:
        logger.error("Error al listar canales de venta= %s",e)
        raise HTTPException(status_code=500, detail="Error inesperado al listar canales de venta")
    except Exception as e:
        logger.exception("Error inesperado al listar canales de venta")
        raise HTTPException(status_code=500, detail="Error inesperado al listar canales de venta")


def obtener_canal_venta(db: Session, id_canal: int) -> CanalVenta:
    """
    Retorna el canal de venta correspondiente al id_canal.
    """
    logger.debug("Buscando canal de venta con id_canal=%d",id_canal)
    try:
        canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
        if not canal_venta:
            logger.warning("Canal de venta no encontrado, id_canal=%d",id_canal)
            raise HTTPException(
                status_code=404, 
                detail=f"Canal de Venta no encontrado, id_canal={id_canal}"
                )
        logger.info("Canal de venta encontrado, id_canal=%d",id_canal)
        return canal_venta
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error("Error al obtener canal de venta, id_canal=%d: %s",id_canal,e)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener canal de venta")
    except Exception as e:
        logger.exception("Error inesperado al obtener canal de venta, id_canal=%d", id_canal)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener canal de venta")


def crear_canal_venta(db: Session, canal_venta: CanalVentaCreate) -> CanalVenta:
    """
    Crea un nuevo canal de venta en la base de datos.
    """
    logger.debug("Creando canal de venta con datos=%s", canal_venta.model_dump())
    try:
        nuevo_canal_venta = CanalVenta(**canal_venta.model_dump())
        db.add(nuevo_canal_venta)
        db.commit()
        db.refresh(nuevo_canal_venta)
        logger.info("Canal de venta creado con id_canal=%d",nuevo_canal_venta.id_canal )
        return nuevo_canal_venta
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al crear canal de venta: %s",e)
        raise HTTPException(status_code=500, detail="Error inesperado al crear canal de venta")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al crear canal de venta")
        raise HTTPException(status_code=500, detail="Error inesperado al crear canal de venta")


def actualizar_canal_venta(
    db: Session, 
    id_canal: int, 
    canal_venta_data: CanalVentaCreate
    ) -> CanalVenta:
    """
    Actualiza los datos del canal de venta con el id_canal especificado.
    """
    logger.debug(
        "Actualizando canal de venta con id_canal=%d, datos=%s",
        id_canal,
        canal_venta_data.model_dump()
    )
    try:
        canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
        if not canal_venta:
            logger.warning(
                "Intento de actualizar canal de venta inexistente, id_canal=%d",
                id_canal
            )
            raise HTTPException(
                status_code=404,
                detail=f"Canal de Venta no encontrado, id_canal={id_canal}"
                )
        
        # Se actualizan solo los campos enviados (exclude_unset evita sobreescribir con None)
        for key, value in canal_venta_data.model_dump(exclude_unset=True).items():
            setattr(canal_venta, key, value)
        
        db.commit()
        db.refresh(canal_venta)
        logger.info("Canal de venta actualizado correctamente, id_canal=%d",id_canal)
        return canal_venta
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al actualizar canal de venta id=%d: %s",id_canal,e)
        raise HTTPException(status_code=500, detail="Error inesperado al actualizar canal de venta")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al actualizar canal de venta id=%d", id_canal)
        raise HTTPException(status_code=500, detail="Error inesperado al actualizar canal de venta")



def eliminar_canal_venta(db: Session, id_canal: int) -> None:
    """
    Elimina un canal de venta si no tiene ventas asociadas.
    """
    logger.debug("Intentando eliminar canal de venta id_canal=%d",id_canal)
    try:
        canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
        if not canal_venta:
            logger.warning(
                "Intento de eliminar canal de venta inexistente, id_canal=%d",
                id_canal
            )
            raise HTTPException(
                status_code=404, 
                detail=f"Canal de Venta no encontrado, id_canal={id_canal}"
                )
        
        # Revisar si tiene ventas asociadas
        ventas = db.query(Venta).filter(Venta.id_canal == id_canal).all()
        if ventas:
            lista_ids = [venta.id_venta for venta in ventas]
            logger.warning(
                "No se puede eliminar canal de venta id_canal=%d, tiene %d ventas asociadas",
                id_canal,
                len(ventas)
            )
            raise HTTPException(
                status_code=400,
                detail={
                    "error": (
                        f"No se puede eliminar el canal de venta, tiene ventas registradas,"
                        f" id_canal={id_canal}"
                    ),
                    "ventas": lista_ids
                }
            )
        
        db.delete(canal_venta)
        db.commit()
        logger.info("Canal de venta eliminado correctamente, id_canal=%d",id_canal)
        return None
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al eliminar canal de venta id=%d: %s",id_canal,e)
        raise HTTPException(status_code=500, detail="Error inesperado al eliminar canal de venta")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al eliminar canal de venta id=%d", id_canal)
        raise HTTPException(status_code=500, detail="Error inesperado al eliminar canal de venta")
