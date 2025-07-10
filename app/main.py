from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.logger import get_logger, configure_uvicorn_logging
from app.core.setting import settings
from app.db.session import init_db
from app.api.v1.router import api_router

# Configurar uvicorn logging
configure_uvicorn_logging()

logger = get_logger(__name__)

logger.info("Se lee el archivo ENV y se creo la configuración para la app")

# ===== Lifespan (startup/shutdown) =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Iniciando aplicación en entorno: %s", settings.env)
    logger.info("Base de datos: %s", settings.db_path)
    logger.info("Log file: %s", settings.log_path)

    # Inicializar BD (crea tablas si no existen)
    init_db()

    yield  # Aquí corre la app

    # Shutdown
    logger.info("Cerrando aplicación")


# ===== Inicialización FastAPI =====
app = FastAPI(
    title="API de Ventas",
    description="Prototipo API usando FastAPI, SQLAlchemy, Pydantic",
    version="1.0.0",
    debug=settings.env.lower() == "dev",
    lifespan=lifespan,
)

# Conectamos todos los routers que fueron registradosm para cada endpoint en ./app/api/v1/router.py
app.include_router(api_router, prefix="/api/v1")

