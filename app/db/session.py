from sqlalchemy import create_engine, inspect, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from app.db.base import Base
from app.core.logger import get_logger
from app.core.setting import settings

# Importar todos los modelos para que Base los conozca
from app.models.empleado import Empleado
from app.models.venta import Venta
from app.models.sede import Sede
from app.models.canal_venta import CanalVenta

# devuelve un logger con el nombre del módulo
logger = get_logger(__name__)


DATABASE_URL = f"sqlite:///{settings.db_path}"

# Crear engine (conexión a la BD)
# SQLite verifica si el archivo .db existe: Si el archivo no existe, SQLite lo crea automáticamente 
# cuando se hace la primera conexión. Si ya existe, SQLite simplemente lo abre.
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Habilitar Foreign Keys en SQLite
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
    

# Crear fábrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    logger.info("Inicializando base de datos...")

    # Verificar si el archivo de BD ya existía
    db_existed = settings.db_path.exists()
    if db_existed:
        logger.info("La base de datos ya existía: %s", settings.db_path)
    else:
        logger.info("La base de datos no existía y se creará al inicializar tablas")
    
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    model_tables = Base.metadata.tables.keys()

    # Recorre todos los modelos registrados en Base.metadata (cada clase que hereda de Base).
    # Para cada tabla, genera la sentencia SQL CREATE TABLE IF NOT EXISTS ....
    # Ejecuta esas sentencias en la base de datos vinculada al engine.
    # Crear todas las tablas que falten
    Base.metadata.create_all(bind=engine)

    # Revisar qué tablas ya existían y cuáles se crearon ahora
    new_tables = [t for t in model_tables if t not in existing_tables]
    already_exist = [t for t in model_tables if t in existing_tables]

    if new_tables:
        logger.info("Tablas recién creadas: %s", new_tables)
    else:
        logger.info("Ninguna tabla nueva fue creada")

    if already_exist:
        logger.info("Tablas que ya existían: %s", already_exist)
        
    # Listar columnas de cada tabla
    for table_name in inspect(engine).get_table_names():
        columns = inspector.get_columns(table_name)
        col_info = ", ".join([f"{c['name']}({c['type']})" for c in columns])
        logger.info("Tabla %s: %s", table_name, col_info)

    logger.info("Inicialización de base de datos completada")


def get_db():
    # Crear/obtener una nueva sesión (unidad de trabajo) desde la fábrica SessionLocal
    db = SessionLocal()
    try:
        # Entregar la sesión al consumidor (endpoint). En FastAPI, esto es el momento
        # en que el valor se inyecta en la función que depende de get_db (Depends).
        yield db
    finally:
        # Siempre se ejecuta al terminar el request (normal o con excepción).
        # Cerrar la sesión libera recursos (conexiones, cursores) y evita fugas.
        db.close()