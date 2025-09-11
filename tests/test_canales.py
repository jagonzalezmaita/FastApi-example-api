from app.schemas.canal_venta import CanalVentaOut

# =============== Listar canales de venta ===============

def test_listar_canales(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir la lista
    de todos los canales de venta. Esto es válido para los usuarios con cualquiera de los roles: 
    administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/canales/", headers=headers)
    assert response.status_code == 200
    # Parsear la lista de dicts a lista de schemas
    canales = [CanalVentaOut(**e) for e in response.json()]
    # Validar
    assert len(canales) > 0
    assert all(isinstance(c, CanalVentaOut) for c in canales)


def test_listar_canales_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna lista y genera error
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/canales/", headers=headers)
    assert response.status_code == 401


# =============== Listar canal de venta usando su ID ===============

def test_datos_canal_id(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir los datos
    de un canal de venta por medio de su ID recibido. Esto es válido para los usuarios con 
    cualquiera de los roles: administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/canales/1", headers=headers)
    assert response.status_code == 200
    # Validar contra el schema
    canal = CanalVentaOut(**response.json())
    assert isinstance(canal, CanalVentaOut)
    assert canal.id_canal == 1
    assert canal.canal == "Publicidad en Google"


def test_datos_canal_id_no_integer(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID de tipo
    no INTEGER no recibe informacion del canal de venta y genera un error 422 por validación 
    del tipo de dato.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/canales/q", headers=headers)
    assert response.status_code == 422


def test_datos_canal_id_no_existe(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID no existente
    en DB no recibe informacion del canal de venta y genera un error 404 por Canal no encontrado.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/canales/100", headers=headers)
    assert response.status_code == 404


def test_datos_canal_id_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna los datos del
    canal de venta del ID recibido
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/canales/1", headers=headers)
    assert response.status_code == 401


# =============== Crear canal de venta ===============

def test_crear_canal(client, token_factory):
    '''
    Test para probar crear un canal de venta. Esto es válido para los usuarios con rol: 
    administrador, ya que tienen permiso CREATE
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/canales/",
        headers=headers,
        json={
                "tipo_canal": "otro",
                "canal": "WhatsApp"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    canal = CanalVentaOut(**response.json())
    assert isinstance(canal, CanalVentaOut)
    assert canal.canal == "WhatsApp"


def test_crear_canal_rol_invalido(client, token_factory):
    '''
    Test para probar que al crear un canal de venta con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/canales/",
        headers=headers,
        json={
                "tipo_canal": "otro",
                "canal": "WhatsApp"
            }
    )    
    
    assert response.status_code == 403


def test_crear_canal_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar crear un canal de venta sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.post(
        "/api/v1/canales/",
        headers=headers,
        json={
                "tipo_canal": "otro",
                "canal": "WhatsApp"
            }
    )
    assert response.status_code == 401


# =============== Actualizar canal de venta ===============

def test_actualizar_canal(client, token_factory):
    '''
    Test para probar actualizar datos de un canal de venta usando su ID. Esto es válido para los 
    usuarios con cualquiera de los roles: administrador, supervisor ya que tienen permiso UPDATE
    '''
    token = token_factory("super", "user123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/canales/1",
        headers=headers,
        json={
                "tipo_canal": "publicidad"
            }
    )  
    
    assert response.status_code == 200
    # Validar contra el schema
    canal = CanalVentaOut(**response.json())
    assert isinstance(canal, CanalVentaOut)
    assert canal.tipo_canal == "publicidad"


def test_actualizar_canal_id_no_existe(client, token_factory):
    '''
    Test para probar que al actualizar datos de un canal de venta con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/canales/100",
        headers=headers,
        json={
                "tipo_canal": "publicidad"
            }
    )    
    
    assert response.status_code == 404


def test_actualizar_canal_id_no_integer(client, token_factory):
    '''
    Test para probar que al actualizar datos de un canal de venta con un id tipo no Integer se 
    genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/canales/q",
        headers=headers,
        json={
                "tipo_canal": "publicidad"
            }
    )    
    
    assert response.status_code == 422


def test_actualizar_canal_rol_invalido(client, token_factory):
    '''
    Test para probar que al actualizar datos de un canal de venta con un rol no válido (vendedor) 
    se genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/canales/1",
        headers=headers,
        json={
                "tipo_canal": "publicidad"
            }
    )    
    
    assert response.status_code == 403


def test_actualizar_canal_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar actualizar un canal de venta sin un JWT válido, genera 
    error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/canales/1",
        headers=headers,
        json={
                "tipo_canal": "publicidad"
            }
    )
    assert response.status_code == 401


# =============== Eliminar canal de venta ===============

def test_eliminar_canal(client, token_factory):
    '''
    Test para probar eliminar datos de un canal de venta usando ID. Esto es válido para los 
    usuarios con rol: administrador, ya que tienen permiso DELETE. 
    Primero se crea un canal de venta y con su id retornado se busca para eliminar.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    
    # Crear un canal de venta para luego eliminarlo
    response = client.post(
        "/api/v1/canales/",
        headers=headers,
        json={
                "tipo_canal": "otro",
                "canal": "WhatsApp"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    canal = CanalVentaOut(**response.json())
    assert isinstance(canal, CanalVentaOut)
    id_canal_creado = canal.id_canal
    
    # Eliminar canal de venta utilizando el ID del canal de venta recien creado
    response = client.delete(
        f"/api/v1/canales/{id_canal_creado}",
        headers=headers
    )    
    
    assert response.status_code == 204


def test_eliminar_canal_con_venta(client, token_factory):
    '''
    Test para probar eliminar datos de un canal de venta usando ID pero con al menos una venta 
    registrada lo que retornara error 400 porque no se puede eliminar el canale de venta que 
    tiene ventas  registradas
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/canales/1",
        headers=headers
    )
    
    assert response.status_code == 400


def test_eliminar_canal_id_no_existe(client, token_factory):
    '''
    Test para probar que al eliminar datos de un canal de venta con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/canales/100",
        headers=headers
    )    
    
    assert response.status_code == 404


def test_eliminar_canal_id_no_integer(client, token_factory):
    '''
    Test para probar que al eliminar datos de un canal de venta con un id tipo no Integer 
    se genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/canales/q",
        headers=headers
    )    
    
    assert response.status_code == 422


def test_eliminar_canal_rol_invalido(client, token_factory):
    '''
    Test para probar que al eliminar datos de un canal de venta con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/canales/1",
        headers=headers
    )    
    
    assert response.status_code == 403


def test_eliminar_canal_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar eliminar un canal de venta sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/canales/1",
        headers=headers
    )
    assert response.status_code == 401