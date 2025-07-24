from fastapi import APIRouter
from app.api.v1.endpoints import empleados, sedes, canales, ventas, auth
from app.core.logger import get_logger

logger = get_logger(__name__)


# Se registra el router de cada endpoints  
api_router = APIRouter()
try:
    api_router.include_router(empleados.router)
    api_router.include_router(sedes.router)
    api_router.include_router(canales.router)
    api_router.include_router(ventas.router)
    api_router.include_router(auth.router)
    logger.info("Routers de la API V1 registrados correctamente")
except Exception as e:
    logger.exception("Error registrando routers de la API V1")
    raise
