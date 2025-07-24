from sqlalchemy import create_engine, inspect, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from app.db.base import Base
from app.core.logger import get_logger
from app.core.setting import settings

# Importar todos los modelos para que Base los registre en metadata
from app.models.empleado import Empleado
from app.models.venta import Venta
from app.models.sede import Sede
from app.models.canal_venta import CanalVenta
from app.models.usuario import Usuario
from app.models.rol import Rol
from app.models.permiso import Permiso


logger = get_logger(__name__)


DATABASE_URL = f"sqlite:///{settings.db_path}"

# Crear conexión a SQLite
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Habilitar Foreign Keys en SQLite
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
    logger.debug("PRAGMA foreign_keys=ON ejecutado en SQLite")

# Crear fábrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    '''
    Inicializa la base de datos: crea tablas si no existen,
    lista columnas y registra en logs.
    '''    
    logger.info("Inicializando base de datos...")
    
    try:
        db_existed = settings.db_path.exists()
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        model_tables = Base.metadata.tables.keys()
        
        # Crear tablas que no existan
        Base.metadata.create_all(bind=engine)
        
        new_tables = [t for t in model_tables if t not in existing_tables]
        already_exist = [t for t in model_tables if t in existing_tables]
        
        if db_existed:
            logger.info("La base de datos ya existía: %s", settings.db_path)
        else:
            logger.info("La base de datos no existía y fue creada")
        
        if new_tables:
            logger.info("Tablas recién creadas: %s", new_tables)
        if already_exist:
            logger.debug("Tablas que ya existían: %s", already_exist)
        
        # Listar columnas de cada tabla
        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            col_info = ", ".join([f"{c['name']}({c['type']})" for c in columns])
            logger.debug("Tabla %s: %s", table_name, col_info)
        
        logger.info("Inicialización de base de datos completada")
    except SQLAlchemyError as e:
        logger.exception("Error al inicializar la base de datos")
        raise


def get_db():
    '''
    Provee una sesión de BD (Session) a cada request.
    Se asegura de cerrarla al finalizar.
    '''
    # Crear/obtener una nueva sesión (unidad de trabajo) desde la fábrica SessionLocal
    db = SessionLocal()
    logger.debug("Sesión de base de datos iniciada")
    try:
        yield db
    except SQLAlchemyError:
        logger.exception("Error en operación de base de datos")
        raise
    finally:
        db.close()
        logger.debug("Sesión de base de datos cerrada")