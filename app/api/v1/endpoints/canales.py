from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.canal_venta import CanalVentaCreate, CanalVentaOut, CanalVentaUpdate
from app.services import canal_service

# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para canales de ventas.
router = APIRouter(prefix="/canales", tags=["Canales"])


# GET: buscar todos los canales de ventas registrados en la DB
@router.get("/", response_model=list[CanalVentaOut])
def listar_canales_ventas(db: Session = Depends(get_db)):
    return canal_service.listar_canales_ventas(db)


# GET: buscar un canal de venta usando su id_canal
@router.get("/{id_canal}", response_model=CanalVentaOut)
def obtener_canales_ventas(id_canal: int, db: Session = Depends(get_db)):
    return canal_service.obtener_canal_venta(db, id_canal)


# POST: crear un nuevo canal de venta
@router.post("/", response_model=CanalVentaOut, status_code=201)
def crear_canal_venta(canal_venta: CanalVentaCreate, db: Session = Depends(get_db)):
    return canal_service.crear_canal_venta(db, canal_venta)


# PUT: actualiza los datos de un canal de venta usando su id_canal
@router.put("/{id_canal}", response_model=CanalVentaOut)
def actualizar_canal_venta(id_canal: int, canal_venta_data: CanalVentaUpdate, db: Session = Depends(get_db)):
    return canal_service.actualizar_canal_venta(db, id_canal, canal_venta_data)

# DELETE: elimina un canal de venta usando su id_canal
@router.delete("/{id_canal}", status_code=204)
def eliminar_canal_venta(id_canal: int, db: Session = Depends(get_db)):
    return canal_service.eliminar_canal_venta(db, id_canal)