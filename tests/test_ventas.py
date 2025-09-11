from datetime import datetime
from app.schemas.venta import VentaOut


# =============== Listar ventas ===============

def test_listar_ventas(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir la lista
    de todas las ventas. Esto es válido para los usuarios con cualquiera de los roles: 
    administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/ventas/", headers=headers)
    assert response.status_code == 200
    # Parsear la lista de dicts a lista de schemas
    ventas = [VentaOut(**v) for v in response.json()]
    # Validar
    assert len(ventas) > 0
    assert all(isinstance(v, VentaOut) for v in ventas)


def test_listar_ventas_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna lista y genera error
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/ventas/", headers=headers)
    assert response.status_code == 401


# =============== Listar venta usando su ID ===============

def test_datos_venta_id(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir los datos
    de una venta por medio de su ID recibido. Esto es válido para los usuarios con cualquiera 
    de los roles: administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/ventas/1", headers=headers)
    assert response.status_code == 200
    # Validar contra el schema
    venta = VentaOut(**response.json())
    assert isinstance(venta, VentaOut)
    assert venta.id_venta == 1
    assert venta.fecha == datetime.strptime("2024-01-12", "%Y-%m-%d").date()


def test_datos_venta_id_no_integer(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID de tipo
    no INTEGER no recibe informacion de una venta y genera un error 422 por validación del tipo
    de dato.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/ventas/q", headers=headers)
    assert response.status_code == 422


def test_datos_venta_id_no_existe(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID no existente
    en DB no recibe informacion de la venta y genera un error 404 por Venta no encontrado.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/ventas/200", headers=headers)
    assert response.status_code == 404


def test_datos_venta_id_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna los datos de la
    venta del ID recibido
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/ventas/1", headers=headers)
    assert response.status_code == 401


# =============== Crear venta ===============

def test_crear_venta(client, token_factory):
    '''
    Test para probar crear una venta. Esto es válido para los usuarios con cualquiera de los 
    roles: administrador, supervisor, vendedor ya que tienen permiso CREATE
    '''
    token = token_factory("super", "user123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/ventas/",
        headers=headers,
        json={
                "fecha": "2024-12-02",
                "tipo_empresa": "persona",
                "precio_venta": 210000.50,
                "costo_venta": 180000.25,
                "id_empleado": 4,
                "id_sede": 1,
                "id_canal": 10
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    venta = VentaOut(**response.json())
    assert isinstance(venta, VentaOut)
    assert venta.fecha == datetime.strptime("2024-12-02", "%Y-%m-%d").date()


def test_crear_venta_id_vinculados_no_existen(client, token_factory):
    '''
    Test para probar que al crear una venta con al menos uno de los IDs vinculados (id_empleado,
    id_sede,id_canal) no existen en la DB se genera un error 400
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/ventas/",
        headers=headers,
        json={
                "fecha": "2024-12-02",
                "tipo_empresa": "persona",
                "precio_venta": 210000.50,
                "costo_venta": 180000.25,
                "id_empleado": 19,
                "id_sede": 8,
                "id_canal": 5
            }
    )    
    
    assert response.status_code == 400


def test_crear_venta_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar crear una venta sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.post(
        "/api/v1/ventas/",
        headers=headers,
        json={
                "fecha": "2024-12-02",
                "tipo_empresa": "persona",
                "precio_venta": 210000.50,
                "costo_venta": 180000.25,
                "id_empleado": 9,
                "id_sede": 8,
                "id_canal": 5
            }
    )
    assert response.status_code == 401