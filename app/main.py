from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

# Configuración inicial de logging
from app.core.logger import get_logger, configure_uvicorn_logging
configure_uvicorn_logging()
logger = get_logger(__name__)

# Configuración/entorno
from app.core.setting import settings
logger.info(f"Carga de archivo ENV y creación de la configuración para ENTORNO: {settings.env}")

from app.db.session import init_db
from app.api.v1.router import api_router

# Rate limiting
from app.core.limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# Middleware de CORS
from fastapi.middleware.cors import CORSMiddleware


# ===== Lifespan (startup/shutdown) =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    Ciclo de vida de la aplicación FastAPI (startup/shutdown).
        - En startup: inicializa recursos críticos como la base de datos. 
        Si ocurre un error crítico (ej. fallo al inicializar la DB), se registra 
        y se detiene el arranque de la aplicación levantando una excepción.        
        - En shutdown: libera recursos abiertos (conexiones, hilos, etc.)
        antes de que la aplicación se cierre.
    Cualquier excepción lanzada aquí impide que la app se inicie
    y no será manejada por middlewares ni exception handlers.
    '''
    try:
        # Startup
        logger.info("Iniciando aplicación en entorno: %s", settings.env)
        logger.info("Base de datos: %s", settings.db_path)
        logger.info("Log file: %s", settings.log_path)
        # Inicializar BD
        init_db()
        logger.info("Base de datos inicializada correctamente")
        logger.info("Esperando la llegada de la primera request...")
        yield  # Aquí corre la app
    except Exception:
        logger.exception("Error durante el startup/shutdown de la aplicación")
        raise  # Detiene la app
    finally:
        # Shutdown (se ejecuta incluso si hubo error en yield)
        logger.info("Cerrando aplicación")


# ===== Inicialización FastAPI =====
app = FastAPI(
    title="API de Ventas",
    description="Prototipo API usando FastAPI, SQLAlchemy, Pydantic",
    version="1.0.0",
    debug=settings.env.lower() == "dev",
    lifespan=lifespan,
)


# Para producción debes restringir allow_origins a los dominios válidos.
origins = [
    "http://localhost",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # Lista de orígenes permitidos
    allow_credentials=False,        # Permitir cookies o auth headers. JWT no necesita cookies
    allow_methods=["*"],            # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],            # Cabeceras que se aceptan
)


# Inicializa el limiter en el state de la app
app.state.limiter = limiter

# Agregar middleware de Rate Limiting
app.add_middleware(SlowAPIMiddleware)


@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    '''
    Middleware global para capturar excepciones no manejadas en endpoints.
    - HTTPException se deja pasar, FastAPI la maneja normalmente.
    - Cualquier otro error se loguea y se devuelve 500 al cliente.
    '''
    try:
        response = await call_next(request)
        return response
    except HTTPException as http_exc:
        logger.warning("HTTPException: %s - %s", http_exc.status_code, http_exc.detail)
        raise  # FastAPI maneja la respuesta
    except Exception as exc:
        # Cualquier otro error inesperado
        logger.exception("Error inesperado en request: %s %s", request.method, request.url)
        return JSONResponse(
            status_code=500,
            content={"detail": "Error inesperado"}
        )


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    '''
    Formatea todas las HTTPException para devolver {"error": {"code": int, "detail": str}}
    '''
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "detail": exc.detail
            }
        }
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    '''
    Captura cualquier excepción no manejada en todo el ciclo.
    '''
    logger.exception("Excepción no manejada en %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "detail": "Error inesperado en el servidor"
            }
        }
    )


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    '''
    Captura las excepciones relacionadas con Rate Limit y les da formato
    '''
    logger.warning("Rate limit excedido en %s %s", request.method, request.url)
    return JSONResponse(
        status_code=429,
        content={
            "error": {
                "code": 429,
                "detail": "Demasiadas solicitudes. Intenta de nuevo más tarde."
            }
        },
        headers={"Retry-After": "60"},  # opcional: indica cuánto esperar
    )


# Cargar todos los routers de endpoints en tiempo de arranque
try:
    app.include_router(api_router, prefix="/api/v1")
    logger.info("Routers de la API registrados correctamente")
except Exception:
    logger.exception("Error registrando routers de la API")
    raise # El proceso termina si falla

