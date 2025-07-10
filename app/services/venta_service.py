from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.venta import Venta
from app.models.empleado import Empleado
from app.models.sede import Sede
from app.models.canal_venta import CanalVenta
from app.schemas.venta import VentaCreate


def listar_ventas(db: Session):
    '''
        Retorna el listado de todas las ventas registradas en la tabla venta de la DB, utilizando
        la Session recibida.
    ''' 
    return db.query(Venta).all()


def obtener_venta(db: Session, id_venta: int):
    '''
        Retorna el registro correspondiente a la venta con el id_venta y Session recibida
    '''
    venta = db.query(Venta).filter(Venta.id_venta == id_venta).first()
    if not venta:
        raise HTTPException(status_code=404, detail=f"Venta no encontrada, id_venta: {id_venta}")
    return venta


def crear_venta(db: Session, venta: VentaCreate):
    '''
        Crea un registro de venta en la tabla venta de la DB con los datos y Session recibida.
        Además, antes de crear el registro verifica que el id_empleado, id_canal e id_sede existan
        en la DB.
    '''
    errores = []

    # Validaciones de existencia de empleado, canal y sede (FK de la tabla)
    if not db.query(Empleado).filter(Empleado.id_empleado == venta.id_empleado).first():
        errores.append(f"No existe id_empleado: {venta.id_empleado}")

    if not db.query(Sede).filter(Sede.id_sede == venta.id_sede).first():
        errores.append(f"No existe id_sede: {venta.id_sede}")

    if not db.query(CanalVenta).filter(CanalVenta.id_canal == venta.id_canal).first():
        errores.append(f"No existe id_canal: {venta.id_canal}")

    if errores:
        raise HTTPException(status_code=400, detail={"errores": errores})

    # Crear el objeto Venta a partir del schema recibido (Pydantic → dict → ORM)
    nueva_venta = Venta(**venta.model_dump())
    # Añadir el objeto a la sesión (pendiente de guardarse en la base de datos)
    db.add(nueva_venta)
    # Confirmar cambios
    db.commit()
    # Actualizar el objeto con los valores generados en la BD (ej. id autoincremental)
    db.refresh(nueva_venta)
    return nueva_venta

