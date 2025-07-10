from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.sede import Sede
from app.models.venta import Venta
from app.schemas.sede import SedeCreate, SedeUpdate


def listar_sedes(db: Session) -> list[Sede]:
    '''
        Retorna el listado de todas las sedes registradas en la tabla sede de la DB, utilizando
        la Session recibida.
    ''' 
    return db.query(Sede).all()


def obtener_sede(db: Session, id_sede: int) -> Sede:
    '''
        Retorna el registro correspondiente a la sede con el id_sede y Session recibida.
    '''
    sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
    if not sede:
        raise HTTPException(status_code=404, detail=f"Sede no encontrada, id_sede: {id_sede}")
    return sede


def crear_sede(db: Session, sede: SedeCreate) -> Sede:
    '''
        Crea un registro de una sede en la tabla sede de la DB con los datos y Session recibida.
    '''
    nueva_sede = Sede(**sede.model_dump())
    db.add(nueva_sede)
    db.commit()
    db.refresh(nueva_sede)
    return nueva_sede


def actualizar_sede(db: Session, id_sede: int, sede_data: SedeUpdate) -> Sede:
    '''
        Actualiza en la tabla sede de la DB los datos de la sede correspondiente al 
        id_sede recibido junto con la Sesssion.
    '''
    sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
    if not sede:
        raise HTTPException(status_code=404, detail=f"Sede no encontrada, id_sede: {id_sede}")

    # Se actualizan los datos de la sede recibidos
    for key, value in sede_data.model_dump(exclude_unset=True).items():
        setattr(sede, key, value)
    
    # Confirmar cambios
    db.commit()
    # Actualizar el objeto con los valores generados en la BD (ej. id autoincremental)
    db.refresh(sede)
    return sede



def eliminar_sede(db: Session, id_sede: int) -> None:
    '''
        Elimina una sede de la tabla sede en la DB usando el id_sede y Session recibida solo 
        si no tiene ventas asociadas de lo contrario se lanza excepción con listado id_venta
    '''
    sede = db.query(Sede).filter(Sede.id_sede == id_sede).first()
    if not sede:
        raise HTTPException(status_code=404, detail=f"Sede no encontrada, id_sede: {id_sede}")
    
    # Revisar si la sede tiene ventas
    ventas = db.query(Venta).filter(Venta.id_sede == id_sede).all()
    if ventas:
        lista_ids = [venta.id_venta for venta in ventas]
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"No se puede eliminar la sede porque tiene ventas registradas, id_sede: {id_sede}",
                "ventas": lista_ids
            }
        )
    
    # Eliminar sede de la tabla
    db.delete(sede)
    # Confirmar cambios
    db.commit()
    return None
