from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.logger import get_logger, configure_uvicorn_logging
from app.core.setting import settings
from app.db.session import init_db

# Configurar uvicorn logging
configure_uvicorn_logging()

logger = get_logger(__name__)

logger.info("Se lee el archivo ENV y se creo la configuración para la app")

# ===== Lifespan (startup/shutdown) =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Iniciando aplicación en entorno: %s", settings.env)
    logger.info("📂 Base de datos: %s", settings.db_path)
    logger.info("📝 Log file: %s", settings.log_path)

    # Inicializar BD (crea tablas si no existen)
    init_db()

    yield  # <<<<<< Aquí corre la app

    # Shutdown
    logger.info("🛑 Cerrando aplicación")


# ===== Inicialización FastAPI =====
app = FastAPI(
    title="API de Ventas",
    description="Prototipo para aprender FastAPI con logging y settings",
    version="1.0.0",
    debug=settings.env.lower() == "dev",
    lifespan=lifespan,
)


# ===== Endpoint de prueba =====
@app.get("/ping")
def ping():
    logger.debug("Se recibió una petición GET en /ping")
    return {"message": "pong!"}
