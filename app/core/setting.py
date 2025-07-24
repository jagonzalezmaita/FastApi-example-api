from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Configuración central del proyecto.
    Lee automáticamente el archivo .env y combina con valores por defecto.
    """

    # ========= General =========
    env: str = "DEV"

    # ======= SEGURIDAD / JWT =======
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # ========= Directorios base =========
    base_dir: Path = Field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent)

    # ========= Datos =========
    data_dir: Path

    # ========= Base de datos =========
    database_dir: Path
    database_filename: str


    # ========= Logs =========
    log_dir: Path
    log_filename: str = "api.log"
    log_level: str = Field(default="DEBUG") 
    max_log_size_mb: int = 5
    backup_count: int = 3


    # Configuración de Pydantic
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        case_sensitive=False,
        extra="ignore"
    )

    # ========= Propiedades útiles =========
    '''
    @property convierte un método en un atributo de solo lectura.
        Sin @property → lo llamarías así: settings.facturas_sin_procesar_dir_abs().
        Con @property → lo usas como atributo: settings.facturas_sin_procesar_dir_abs.
    Con @property se comporta como un atributo calculado dinámicamente.
    '''
    @property
    def db_path(self) -> Path:
        """Ruta completa al archivo de base de datos"""
        return (self.base_dir / self.database_dir / self.database_filename).resolve()

    @property
    def log_path(self) -> Path:
        """Ruta completa al archivo de log"""
        return (self.base_dir / self.log_dir / self.log_filename).resolve()

    @property        
    def log_dir_abs(self) -> Path:
        """Ruta al directorio donde se almacena el log"""
        return (self.base_dir / self.log_dir).resolve()


# Instancia global (lee el .env aquí)
settings = Settings()

