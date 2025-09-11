import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.core.security import create_access_token
from app.services.auth_service import autenticar_usuario

# Importar todos los modelos para que Base los registre en metadata
from app.models.empleado import Empleado
from app.models.venta import Venta
from app.models.sede import Sede
from app.models.canal_venta import CanalVenta
from app.models.usuario import Usuario
from app.models.rol import Rol
from app.models.permiso import Permiso

from app.schemas.token import Token

# =============== Configuracion DB de pruebas ===============
# DB de pruebas (SQLite en memoria)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool    # <--- asegura que todas las sesiones compartan la misma memoria
)

# Crea una fábrica de sesiones (SessionLocal) ligada al engine de pruebas en memoria.
# - autocommit=False → se requiere llamar explícitamente a commit() para guardar cambios.
# - autoflush=False → no sincroniza automáticamente cambios pendientes antes de una query.
# - bind=engine → todas las sesiones creadas estarán conectadas al engine definido arriba.
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    '''
    Provee una sesión de BD (Session) a cada request para el ambientes de Test.
    Se asegura de cerrarla al finalizar.
    '''
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# sobreescribir la dependencia "get_db" por "override_get_db" (versión de test)
app.dependency_overrides[get_db] = override_get_db


# =============== Fixtures ===============

@pytest.fixture(scope="function", autouse=True)
def setup_db():
    '''
    Fixture para crea tablas y las llena con datos de Poblar_Tablas.sql si existe.
    
        scope="function" → el fixture se ejecuta una vez por test (cada test empieza con una
        DB nueva).
        
		autouse=True → no necesitas mencionarlo en los tests (def test_xxx(db):), Pytest lo ejecuta 
        automáticamente.
    '''
    # Crear tablas
    Base.metadata.create_all(bind=engine)
    
    # Poblar usando la misma sesión que los tests
    db = TestingSessionLocal()
    
    try:
        sql_path = os.path.join(os.path.dirname(__file__), "..", "data", "Poblar_Tablas.sql")
        if os.path.exists(sql_path):
            with open(sql_path, "r", encoding="utf-8") as f:
                raw_sql = f.read()
            for statement in raw_sql.split(";"):
                stmt = statement.strip()
                if stmt:
                    db.execute(text(stmt))
            db.commit()
        yield
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    '''
    Devuelve un TestClient. TestClient es la clase de FastAPI que simula requests HTTP contra 
    la API, sin necesidad de levantar un servidor real.
    '''
    return TestClient(app)


@pytest.fixture
def token_factory():
    '''Devuelve un token válido.'''
    def _make_token(username: str, password: str) -> Token:
        # Reutilizamos la sesión de override_get_db
        db = next(override_get_db())
        try:
            usuario = autenticar_usuario(db, username, password)
            if not usuario:
                raise ValueError(f"Usuario {username} no autenticado")
            token_str = create_access_token(data={"sub": usuario.username, "rol": usuario.rol.nombre})
            return Token(access_token=token_str, token_type="bearer")        
        finally:
            db.close()
    return _make_token


@pytest.fixture
def token_invalido()->Token:
    '''Devuelve un token inválido.'''
    return Token(access_token='NoValido', token_type="bearer") 