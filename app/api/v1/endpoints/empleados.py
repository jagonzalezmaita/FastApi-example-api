from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.empleado import EmpleadoOut, EmpleadoCreate, EmpleadoUpdate
from app.services import empleado_service

# Este router define las rutas CRUD (GET, POST, PUT, DELETE) para empleados.
router = APIRouter(prefix="/empleados", tags=["Empleados"])

# GET: buscar todos los empleados registrados en la DB
@router.get("/", response_model=list[EmpleadoOut])
def listar_empleados(db: Session = Depends(get_db)):
    return empleado_service.listar_empleados(db)


# GET: buscar un empleado usando su id_empleado
@router.get("/{id_empleado}", response_model=EmpleadoOut)
def obtener_empleado(id_empleado: int, db: Session = Depends(get_db)):
    return empleado_service.obtener_empleado(db, id_empleado)


# POST: crear un nuevo empleado
@router.post("/", response_model=EmpleadoOut, status_code=201)
def crear_empleado(empleado: EmpleadoCreate, db: Session = Depends(get_db)):
    return empleado_service.crear_empleado(db, empleado)


# PUT: actualiza los datos de un empleado usando su id_empleado
@router.put("/{id_empleado}", response_model=EmpleadoOut)
def actualizar_empleado(id_empleado: int, empleado_data: EmpleadoUpdate, db: Session = Depends(get_db)):
    return empleado_service.actualizar_empleado(db, id_empleado, empleado_data)

# DELETE: elimina un empleado usando su id_empleado
@router.delete("/{id_empleado}", status_code=204)
def eliminar_empleado(id_empleado: int, db: Session = Depends(get_db)):
    return empleado_service.eliminar_empleado(db, id_empleado)