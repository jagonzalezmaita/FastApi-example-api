import logging
from logging.handlers import RotatingFileHandler
from app.core.setting import settings


# Crear carpeta de logs si no existe
settings.log_dir_abs.mkdir(parents=True, exist_ok=True)

# ===== Handler archivo .log =====
# Handler que escribe en un archivo y lo rota automáticamente cuando alcanza un tamaño máximo.
file_handler = RotatingFileHandler(
    settings.log_path,
    maxBytes=settings.max_log_size_mb * 1024 * 1024,
    backupCount=settings.backup_count,
    encoding="utf-8"
)
# Formato de mensajes para el archivo log
file_formatter  = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
file_handler.setFormatter(file_formatter )


# ===== Handler consola =====
console_handler = logging.StreamHandler()
console_formatter = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%H:%M:%S"
)
console_handler.setFormatter(console_formatter)


# Configuración básica global (configurar el root logger), todos los loggers creados van a compartir 
# la misma configuración global, pero si otras librerias reescriben el level, podria ser ignorado 
# mi configuracion del level
# todos los módulos escriben en el mismo archivo
logging.basicConfig(
    level=settings.log_level.upper(),
    handlers=[file_handler,console_handler]
)

# Devuelve un logger si no se agrega handlers (este es el caso), sus mensajes se propagarán al root 
# y por tanto llegarán a file_handler y console_handler.
def get_logger(name: str) -> logging.Logger:
    '''Obtiene un logger configurado para un módulo.'''
    logger = logging.getLogger(name)
    # Se fuerza a que el logger tome el level asignado en settings, si no existe toma por defecto DEBUG
    logger.setLevel(getattr(logging, settings.log_level.upper(), logging.DEBUG))
    # logger.propagate = True  # para que los logs pasen al root logger, por defecto ya viene como True
    return logger

# ===== Logger interno =====
logger = logging.getLogger(__name__)

#===== Integrar logs de Uvicorn =====
def configure_uvicorn_logging():
    '''
    Copia los logs de Uvicorn al archivo log, sin alterar
    la salida normal en consola.
    '''
    uvicorn_loggers = ["uvicorn", "uvicorn.error", "uvicorn.access"]
    for name in uvicorn_loggers:
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.setLevel(getattr(logging, settings.log_level.upper(), logging.DEBUG))
        # Solo añadir file_handler si no existe ya para evitar duplicados y no es necesario console_handler
        if not any(isinstance(h, RotatingFileHandler) for h in uvicorn_logger.handlers):
            uvicorn_logger.addHandler(file_handler)
        uvicorn_logger.propagate = False
    
    logger.debug("Configuración de logging inicializada correctamente")
