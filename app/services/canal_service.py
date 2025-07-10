from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.canal_venta import CanalVenta
from app.models.venta import Venta
from app.schemas.canal_venta import CanalVentaCreate, CanalVentaCreate


def listar_canales_ventas(db: Session) -> list[CanalVenta]:
    '''
        Retorna el listado de todos los canales de ventas registrados en la tabla canal_venta de la DB, 
        utilizando la Session recibida.
    ''' 
    return db.query(CanalVenta).all()


def obtener_canal_venta(db: Session, id_canal: int) -> CanalVenta:
    '''
        Retorna el registro correspondiente al canal de venta con el id_canal y Session recibida.
    '''
    canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
    if not canal_venta:
        raise HTTPException(status_code=404, detail=f"Canal de Venta no encontrado, id_canal: {id_canal}")
    return canal_venta


def crear_canal_venta(db: Session, canal_venta: CanalVentaCreate) -> CanalVenta:
    '''
        Crea un registro del canal de venta en la tabla canal_venta de la DB con los datos y Session recibida.
    '''
    nuevo_canal_venta = CanalVenta(**canal_venta.model_dump())
    db.add(nuevo_canal_venta)
    db.commit()
    db.refresh(nuevo_canal_venta)
    return nuevo_canal_venta


def actualizar_canal_venta(db: Session, id_canal: int, canal_venta_data: CanalVentaCreate) -> CanalVenta:
    '''
        Actualiza en la tabla canal_venta de la DB los datos del canal de venta correspondiente al 
        id_canal recibido junto con la Sesssion.
    '''
    canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
    if not canal_venta:
        raise HTTPException(status_code=404, detail=f"Canal de Venta no encontrado, id_canal: {id_canal}")

    # Se actualizan los datos del canal de venta recibidos
    for key, value in canal_venta_data.model_dump(exclude_unset=True).items():
        setattr(canal_venta, key, value)
    
    # Confirmar cambios
    db.commit()
    # Actualizar el objeto con los valores generados en la BD (ej. id autoincremental)
    db.refresh(canal_venta)
    return canal_venta



def eliminar_canal_venta(db: Session, id_canal: int) -> None:
    '''
        Elimina un canal de venta de la tabla canal_venta en la DB usando el id_canal y Session 
        recibida si no tiene ventas asociadas de lo contrario se lanza excepción con listado id_venta
    '''
    canal_venta = db.query(CanalVenta).filter(CanalVenta.id_canal == id_canal).first()
    if not canal_venta:
        raise HTTPException(status_code=404, detail=f"Canal de Venta no encontrado, id_canal: {id_canal}")
    
    # Revisar si canal de venta tiene ventas
    ventas = db.query(Venta).filter(Venta.id_canal == id_canal).all()
    if ventas:
        lista_ids = [venta.id_venta for venta in ventas]
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"No se puede eliminar el canal de venta, tiene ventas registradas, id_canal: {id_canal}",
                "ventas": lista_ids
            }
        )
    
    # Eliminar canal de venta de la tabla
    db.delete(canal_venta)
    # Confirmar cambios
    db.commit()
    return None
