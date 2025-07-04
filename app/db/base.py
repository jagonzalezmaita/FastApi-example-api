from sqlalchemy.orm import declarative_base
from app.core.logger import get_logger

# devuelve un logger con el nombre del módulo
logger = get_logger(__name__)

Base = declarative_base()
