from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError
from app.db.session import get_db
from app.models.usuario import Usuario
from app.schemas.token import TokenData, Token
from app.core.security import verify_password, create_access_token, decode_token
from app.core.logger import get_logger

logger = get_logger(__name__)

# OAuth2 con Password Flow: /login será el endpoint de autenticación.
# crea una dependencia que extrae el token JWT de la request.
# tokenUrl="/api/v1/auth/login" no es usado por el runtime, sino por Swagger/OpenAPI. Debe apuntar
# al endpoint de login para que Swagger UI guarda el token y lo adjunta automáticamente en todas 
# las requests siguientes en la documentacion.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def autenticar_usuario(db: Session, username: str, password: str) -> Usuario | None:
    '''
    Autentica al usuario verificando username y password.
    Retorna el objeto Usuario si es válido, o None si no lo es.
    '''
    logger.debug("Autenticando usuario username=%s", username)
    try:
        usuario = db.query(Usuario).filter(Usuario.username == username).first()
        if not usuario or not verify_password(password, usuario.password_hash):
            logger.warning("Intento de login fallido para username=%s", username)
            return None
        logger.info("Usuario autenticado correctamente username=%s", username)
        return usuario
    except Exception as e:
        logger.exception("Error inesperado al autenticar usuario username=%s", username)
        raise HTTPException(status_code=500, detail="Error interno en autenticación")


def login(db: Session, form_data: OAuth2PasswordRequestForm) -> Token:
    '''
    Genera un JWT para el usuario autenticado.
    '''
    usuario = autenticar_usuario(db, form_data.username, form_data.password)
    if not usuario:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    access_token = create_access_token(data={
        "sub": usuario.username,
        "rol": usuario.rol.nombre
    })
    logger.info("Token generado para usuario=%s rol=%s", usuario.username, usuario.rol.nombre)
    return Token(access_token=access_token, token_type="bearer")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Usuario:
    '''
    Extrae y valida el usuario a partir de un JWT.
    '''
    logger.debug("Validando token JWT")
    try:
        payload = decode_token(token)
        
        # Validación mediante schema Pydantic
        token_data = TokenData(
            username=payload.get("sub"),
            rol=payload.get("rol")
        )
        if token_data.username is None or token_data.rol is None:
            logger.warning("Token inválido: faltan claims requeridos")
            raise HTTPException(status_code=401, detail="Token inválido")
        
    except JWTError as e:
        logger.warning("Token inválido o expirado: %s", e)
        raise HTTPException(status_code=401, detail="Token inválido")
    usuario = db.query(Usuario).filter(Usuario.username == token_data.username).first()
    if usuario is None:
        logger.warning("Usuario no encontrado en DB username=%s", token_data.username)
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    
    logger.info("Token válido para usuario=%s", token_data.username)
    return usuario
