from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.empleado import Empleado
from app.models.venta import Venta
from app.schemas.empleado import EmpleadoCreate, EmpleadoUpdate


def listar_empleados(db: Session) -> list[Empleado]:
    '''
        Retorna el listado de todos los empleados registrados en la tabla empleado de la DB, utilizando
        la Session recibida.
    ''' 
    return db.query(Empleado).all()


def obtener_empleado(db: Session, id_empleado: int) -> Empleado:
    '''
        Retorna el registro correspondiente al empleado con el id_empleado y Session recibida.
    '''
    empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
    if not empleado:
        raise HTTPException(status_code=404, detail=f"Empleado no encontrado, id_empleado: {id_empleado}")
    return empleado


def crear_empleado(db: Session, empleado: EmpleadoCreate) -> Empleado:
    '''
        Crea un registro de empleado en la tabla empleado de la DB con los datos y Session recibida.
    '''
    nuevo_empleado = Empleado(**empleado.model_dump())
    db.add(nuevo_empleado)
    db.commit()
    db.refresh(nuevo_empleado)
    return nuevo_empleado


def actualizar_empleado(db: Session, id_empleado: int, empleado_data: EmpleadoUpdate) -> Empleado:
    '''
        Actualiza en la tabla empleado de la DB los datos del empleado correspondiente al 
        id_empleado recibido junto con la Sesssion.
    '''
    empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
    if not empleado:
        raise HTTPException(status_code=404, detail=f"Empleado no encontrado, id_empleado: {id_empleado}")

    # Se actualizan los datos del empleado recibidos
    for key, value in empleado_data.model_dump(exclude_unset=True).items():
        setattr(empleado, key, value)
    
    # Confirmar cambios
    db.commit()
    # Actualizar el objeto con los valores generados en la BD (ej. id autoincremental)
    db.refresh(empleado)
    return empleado



def eliminar_empleado(db: Session, id_empleado: int) -> None:
    '''
        Elimina un empleado de la tabla empleado en la DB usando el id_empleado y Session recibida
        solo si no tiene ventas asociadas de lo contrario se lanza excepción con listado id_venta
    '''
    empleado = db.query(Empleado).filter(Empleado.id_empleado == id_empleado).first()
    if not empleado:
        raise HTTPException(status_code=404, detail=f"Empleado no encontrado, id_empleado: {id_empleado}")
    
    # Revisar si el empleado tiene ventas
    ventas = db.query(Venta).filter(Venta.id_empleado == id_empleado).all()
    if ventas:
        lista_ids = [venta.id_venta for venta in ventas]
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"No se puede eliminar el empleado porque tiene ventas registradas, id_empleado: {id_empleado}",
                "ventas": lista_ids
            }
        )
    
    # Eliminar empleado de la tabla
    db.delete(empleado)
    # Confirmar cambios
    db.commit()
    return None
