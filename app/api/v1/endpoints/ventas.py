from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.venta import VentaOut, VentaCreate
from app.services import venta_service

# Este router define las rutas CRUD (GET, POST) para ventas.
router = APIRouter(prefix="/ventas", tags=["Ventas"])

# GET: buscar todas las ventas registradas en la DB
@router.get("/", response_model=list[VentaOut])
def listar_ventas(db: Session = Depends(get_db)):
    return venta_service.listar_ventas(db)


# GET: buscar una venta usando su id_venta
@router.get("/{id_venta}", response_model=VentaOut)
def obtener_venta(id_venta: int, db: Session = Depends(get_db)):
    return venta_service.obtener_venta(db, id_venta)


# POST: crear una nueva venta
@router.post("/", response_model=VentaOut, status_code=201)
def crear_venta(venta: VentaCreate, db: Session = Depends(get_db)):
    return venta_service.crear_venta(db, venta)