# FastApi: CRUD API con Autenticación y Roles

Este proyecto es un prototipo de API RESTful desarrollada con **FastAPI**, **Pydantic**, **SQLAlchemy** y **SQLite**, teniendo un enfoque en **seguridad**, **roles/permisos** y **buenas prácticas de arquitectura**.



## 🚀 Características

- **FastAPI 0.116 + Python 3.13**
- **CRUD completo** para empleados, sedes, canales de venta y ventas (read, create).
- **Autenticación JWT** con `OAuth2PasswordBearer`.
- **Autorización por roles y permisos** usando `PermissionChecker`.
- **SQLAlchemy 2.0 + SQLite** como ORM y base de datos.
- **Pydantic v2** con `extra="forbid"` para mayor robustez.
- **Manejo global de errores y logging** centralizado.
- **Documentación OpenAPI/Swagger** con soporte para login automático
- **Arquitectura modular en capas**: `api`, `services`, `models`, `schemas`, `db`, `core`.



## 📂 Estructura del Proyecto
```bash
📦FastApi-example-api
┣ 📂app
┃ ┣ 📂api/v1/endpoints          # Endpoints CRUD y auth
┃ ┣ 📂core                      # Configuración, logger, seguridad, permisos
┃ ┣ 📂db                        # Sesión y base ORM
┃ ┣ 📂models                    # Modelos SQLAlchemy
┃ ┣ 📂schemas                   # Schemas Pydantic
┃ ┣ 📂services                  # Lógica de negocio (empleado, venta, etc.)
┃ ┗ 📜main.py                   # Punto de entrada (lifespan, middlewares, handlers)
┣ 📂data                    # BD SQLite y scripts SQL
┣ 📂logs                    # Archivos de log
┣ 📂scripts                 # Scripts auxiliares
┣ 📜.env                    # Variables de entorno
┣ 📜requirements.txt        # Dependencias
┗ 📜README.md
```



## 🛠️ Instalación y Ejecución
```bash
# 1. Clonar repositorio
git clone https://github.com/jagonzalezmaita/FastApi-example-api.git
cd FastApi-example-api

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar servidor
uvicorn app.main:app --reload

# O
fastapi dev app/main.py

# En mim caso al tener ./log y ./data dentro de la raíz del proyecto y al usar los comandos
# anteriores WatchFiles generaba un exceso de log y use el siguiente comando para dejar
# fuera del WatchFiles esas carpetas:
uvicorn app.main:app --reload --reload-dir . --reload-exclude logs --reload-exclude data


5. Al iniciar la app se verificará si existe la BD y sus tablas, de no existir se crean
luego una vez creada pueden ir a ./data/Poblar_Tablas.sql para cargar data en DB.


```



## 🔑 Autenticación y roles

La API usa JWT + OAuth2PasswordBearer.

1. Obtener un token en /api/v1/auth/login
2. Swagger guardará el token y lo enviará en todas las requests
3. El acceso a endpoints depende del rol y permisos del usuario

>**Nota**: En mi caso utilizo la app [Bruno](https://www.usebruno.com/) para realizar las requests

Ejemplo de token JWT:
```bash
{
  "access_token": "eyJhbGc7OiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInJvbaI6ImFkbWluaXN0cmFkb3IiLCJleHAiOjE3NTczNzkwNzd9.eR0JCOjhiZaoMOEf_bhmDxmZNq13imtMTDvSS5KO43k",
  "token_type": "bearer"
}
```


Ejemplo de payload JWT:
```bash
{
  "sub": "admin",
  "rol": "Administrador",
  "exp": 1736539200
}
```



## 📌 Endpoints

### Auth

* POST /api/v1/auth/login           → login con usuario/contraseña (JWT)
* GET /api/v1/auth/me               → obtener todos los datos del usuario autenticado

### Empleados

* GET /api/v1/empleados             → listar empleados
* GET /api/v1/empleados/{id}        → listar empleado usando id
* POST /api/v1/empleados            → crear empleado
* PUT /api/v1/empleados/{id}        → actualizar datos de empleado
* DELETE /api/v1/empleados/{id}     → eliminar (si no tiene ventas)

### Ventas

* GET /api/v1/ventas                → listar ventas
* GET /api/v1/ventas/{id}            → listar venta usando id
* POST /api/v1/ventas               → crear venta

### Sedes

* GET /api/v1/sedes                 → listar sedes
* GET /api/v1/sedes/{id}            → listar sede usando id
* POST /api/v1/sedes                → crear sede
* PUT /api/v1/sedes/{id}            → actualizar datos de sede
* DELETE /api/v1/sedes/{id}         → eliminar sede

### Canales

* GET /api/v1/canales               → listar canales de venta
* GET /api/v1/canales/{id}          → listar canal de venta usando id
* POST /api/v1/canales              → crear canal de venta
* PUT /api/v1/canales/{id}          → actualizar datos canal de venta
* DELETE /api/v1/canales/{id}       → eliminar canal de venta



## Usuarios con sus roles y permisos que uso

| Username   | Rol            | Permisos                                                                 |
|-----------|----------------|-------------------------------------------------------------------------|
| admin     | administrador  | **empleados**: create, read, update, delete  <br> **sedes**: create, read, update, delete  <br> **canales**: create, read, update, delete  <br> **ventas**: create, read |
| super     | supervisor     | **empleados**: create, read, update  <br> **sedes**: read, update  <br> **canales**: read, update  <br> **ventas**: create, read |
| vendedor  | vendedor       | **empleados**: read  <br> **sedes**: read  <br> **canales**: read  <br> **ventas**: create, read |



## 🔮 Mejoras futuras

* Migraciones con Alembic
* Soporte para Docker
* CI/CD con GitHub Actions
* Tests automatizados
