from fastapi import APIRouter
from app.api.v1.endpoints import empleados, sedes, canales, ventas

# Se registra el router de cada endpoints  
api_router = APIRouter()
api_router.include_router(empleados.router)
api_router.include_router(sedes.router)
api_router.include_router(canales.router)
api_router.include_router(ventas.router)
