from datetime import datetime, UTC, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.setting import settings
from app.core.logger import get_logger

logger = get_logger(__name__)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes


def verify_password(plain_password, hashed_password) -> bool:
    '''
    Verifica que la contraseña plana coincida con el hash almacenado.
    '''
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password) -> str:
    '''
    Retorna el hash bcrypt de una contraseña.
    '''
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    '''
    Crea un JWT firmado con expiración.
    '''
    to_encode = data.copy()
    expire = datetime.now(UTC) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    
    try:
        token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        logger.debug("Access token creado para %s (exp=%s)", data.get("sub"), expire.isoformat())
        return token
    except Exception as e:
        logger.exception("Error al crear token JWT")
        raise


def decode_token(token: str) -> dict:
    '''
    Decodifica y valida un JWT. Lanza JWTError si inválido/expirado.
    '''
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as exc:
        logger.warning("Fallo al decodificar token: %s", exc)
        raise