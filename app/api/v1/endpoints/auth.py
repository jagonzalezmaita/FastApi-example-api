from fastapi import Request
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.token import Token
from app.schemas.usuario import UsuarioOut
from app.services.auth_service import login
from app.services.auth_service import get_current_user
from app.core.logger import get_logger
from app.core.limiter import limiter


logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post(
    "/login", 
    response_model=Token, 
    status_code=200,
    summary="Crea un JWT",
    description="Crea un JWT si es correcta la verificación de username y password en la DB",
    responses={
        200: {"description": "Crea un JWT exitosamente"},
        401: {"description": "Credenciales inválidas"},
        500: {"description": "Error interno en autenticación"}
    }
)
# Sobrescribe el global. máximo 5 intentos de login por IP por minuto (protección fuerza bruta)
@limiter.limit("5/minute")  
def login_usuario(
    request: Request,        # obligatorio para slowapi, aunque no se use
    form_data= Depends(OAuth2PasswordRequestForm), 
    db: Session = Depends(get_db)
):
    '''
    Endpoint de login que retorna un JWT.
    '''
    logger.debug("Solicitud de login para username=%s", form_data.username)
    return login(db, form_data)


@router.get(
    "/me", 
    response_model=UsuarioOut,
    summary="Obtener los datos del usuario actual",
    description="Obtiene los datos del usuario actual registrado en la DB.",
    responses={
        200: {"description": "Datos del usuario actual son obtenidos exitosamente"},
        401: {"description": "Token inválido"},
        500: {"description": "Error inesperado al obtener el usuario actual"}
    }
)
def leer_usuario_actual(usuario=Depends(get_current_user)):
    return usuario