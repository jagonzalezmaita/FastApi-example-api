from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.models.empleado import Empleado
from app.models.venta import Venta
from app.schemas.empleado import EmpleadoCreate, EmpleadoUpdate
from app.core.logger import get_logger

# Logger para este módulo
logger = get_logger(__name__)


def listar_empleados(db: Session) -> list[Empleado]:
    """
    Retorna el listado de todos los empleados registrados en la tabla empleado.
    """
    logger.debug("Consultando todos los empleados")
    try:
        empleados = db.query(Empleado).all()
        logger.info("Se obtuvieron %d empleados", len(empleados))
        return empleados
    except SQLAlchemyError as e:
        logger.error("Error al listar empleados: %s", e)
        raise HTTPException(status_code=500, detail="Error inesperado al listar empleados")
    except Exception as e:
        logger.exception("Error inesperado al listar empleados")
        raise HTTPException(status_code=500, detail="Error inesperado al listar empleados")


def obtener_empleado(db: Session, id_empleado: int) -> Empleado:
    """
    Retorna el empleado correspondiente al id_empleado.
    """
    logger.debug("Buscando empleado con id_empleado=%d", id_empleado)
    try:
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        if not empleado:
            logger.warning("Empleado no encontrado, id_empleado=%d", id_empleado)
            raise HTTPException(
                status_code=404, 
                detail=f"Empleado no encontrado, id_empleado={id_empleado}"
                )
        logger.info("Empleado encontrado: id_empleado=%d", id_empleado)
        return empleado
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error("Error al obtener empleado id=%d: %s", id_empleado, e)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener empleado")
    except Exception as e:
        logger.exception("Error inesperado al obtener empleado id=%d", id_empleado)
        raise HTTPException(status_code=500, detail="Error inesperado al obtener empleado")


def crear_empleado(db: Session, empleado: EmpleadoCreate) -> Empleado:
    """
    Crea un nuevo empleado en la base de datos.
    """
    logger.debug("Creando empleado con datos: %s", empleado.model_dump())
    try:
        nuevo_empleado = Empleado(**empleado.model_dump())
        db.add(nuevo_empleado)
        db.commit()
        db.refresh(nuevo_empleado)
        logger.info("Empleado creado con id_empleado=%d", nuevo_empleado.id_empleado)
        return nuevo_empleado
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al crear empleado: %s", e)
        raise HTTPException(status_code=500, detail="Error interno al crear empleado")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al crear empleado")
        raise HTTPException(status_code=500, detail="Error inesperado al crear empleado")


def actualizar_empleado(db: Session, id_empleado: int, empleado_data: EmpleadoUpdate) -> Empleado:
    """
    Actualiza los datos del empleado con el id_empleado especificado.
    """
    logger.debug(
        "Actualizando empleado con id_empleado=%d, datos=%s",
        id_empleado, 
        empleado_data.model_dump()
    )
    try:
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        if not empleado:
            logger.warning(
                "Intento de actualizar empleado inexistente, id_empleado=%d", 
                id_empleado
            )
            raise HTTPException(
                status_code=404, 
                detail=f"Empleado no encontrado, id_empleado={id_empleado}"
                )
        
        for key, value in empleado_data.model_dump(exclude_unset=True).items():
            setattr(empleado, key, value)
        
        db.commit()
        db.refresh(empleado)
        logger.info("Empleado actualizado correctamente, id_empleado=%d", id_empleado)
        return empleado
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al actualizar empleado id=%d: %s", id_empleado, e)
        raise HTTPException(status_code=500, detail="Error interno al actualizar empleado")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al actualizar empleado id=%d", id_empleado)
        raise HTTPException(status_code=500, detail="Error inesperado al actualizar empleado")



def eliminar_empleado(db: Session, id_empleado: int) -> None:
    """
    Elimina un empleado si no tiene ventas asociadas.
    """
    logger.debug("Intentando eliminar empleado id_empleado=%d", id_empleado)
    try:
        empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
        if not empleado:
            logger.warning(
                "Intento de eliminar empleado inexistente, id_empleado=%d",
                id_empleado
            )
            raise HTTPException(
                status_code=404, 
                detail=f"Empleado no encontrado, id_empleado={id_empleado}"
                )
        
        ventas = db.query(Venta).filter(Venta.id_empleado == id_empleado).all()
        if ventas:
            lista_ids = [venta.id_venta for venta in ventas]
            logger.warning(
                "No se puede eliminar empleado id_empleado=%d, tiene %d ventas asociadas",
                id_empleado, 
                len(ventas)
            )
            raise HTTPException(
                status_code=400,
                detail={
                    "error": (
                        f"No se puede eliminar el empleado, tiene ventas registradas,"
                        f" id_empleado={id_empleado}"
                    ),
                    "ventas": lista_ids
                }
            )
        
        db.delete(empleado)
        db.commit()
        logger.info("Empleado eliminado correctamente, id_empleado=%d", id_empleado)
        return None
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        logger.error("Error al eliminar empleado id=%d: %s", id_empleado, e)
        raise HTTPException(status_code=500, detail="Error interno al eliminar empleado")
    except Exception as e:
        db.rollback()
        logger.exception("Error inesperado al eliminar empleado id=%d", id_empleado)
        raise HTTPException(status_code=500, detail="Error inesperado al eliminar empleado")
