from app.schemas.sede import SedeOut

# # =============== Listar sedes ===============

def test_listar_sedes(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir la lista
    de todas las sedes. Esto es válido para los usuarios con cualquiera de los roles: 
    administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/sedes/", headers=headers)
    assert response.status_code == 200
    # Parsear la lista de dicts a lista de schemas
    sedes = [SedeOut(**s) for s in response.json()]
    # Validar
    assert len(sedes) > 0
    assert all(isinstance(s, SedeOut) for s in sedes)


def test_listar_sedes_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna lista y genera error
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/sedes/", headers=headers)
    assert response.status_code == 401


# =============== Listar sede usando su ID ===============

def test_datos_sede_id(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir los datos
    de una sede por medio de su ID recibido. Esto es válido para los usuarios con 
    cualquiera de los roles: administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/sedes/1", headers=headers)
    assert response.status_code == 200
    # Validar contra el schema
    sede = SedeOut(**response.json())
    assert isinstance(sede, SedeOut)
    assert sede.id_sede == 1
    assert sede.nombre_sede == "Sede Santiago"


def test_datos_sede_id_no_integer(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID de tipo
    no INTEGER no recibe informacion de la sede y genera un error 422 por validación 
    del tipo de dato.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/sedes/q", headers=headers)
    assert response.status_code == 422


def test_datos_sede_id_no_existe(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID no existente
    en DB no recibe informacion de la sede y genera un error 404 por Sede no encontrado.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/sedes/100", headers=headers)
    assert response.status_code == 404


def test_datos_sede_id_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna los datos de la
    sede del ID recibido
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/sedes/1", headers=headers)
    assert response.status_code == 401


# =============== Crear sede ===============

def test_crear_sede(client, token_factory):
    '''
    Test para probar crear una sede. Esto es válido para los usuarios con rol: administrador, 
    ya que tienen permiso CREATE
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/sedes/",
        headers=headers,
        json={
                "nombre_sede": "La Serena II",
                "direccion": "Av. Balmaceda 951",
                "ciudad": "La Serena"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    sede = SedeOut(**response.json())
    assert isinstance(sede, SedeOut)
    assert sede.nombre_sede == "La Serena II"


def test_crear_sede_rol_invalido(client, token_factory):
    '''
    Test para probar que al crear una sede con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/sedes/",
        headers=headers,
        json={
                "nombre_sede": "La Serena II",
                "direccion": "Av. Balmaceda 951",
                "ciudad": "La Serena"
            }
    )    
    
    assert response.status_code == 403


def test_crear_sede_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar crear una sede sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.post(
        "/api/v1/sedes/",
        headers=headers,
        json={
                "nombre_sede": "La Serena II",
                "direccion": "Av. Balmaceda 951",
                "ciudad": "La Serena"
            }
    )
    assert response.status_code == 401


# =============== Actualizar sede ===============

def test_actualizar_sede(client, token_factory):
    '''
    Test para probar actualizar datos de una sede usando su ID. Esto es válido para los 
    usuarios con cualquiera de los roles: administrador, supervisor ya que tienen permiso UPDATE
    '''
    token = token_factory("super", "user123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/sedes/1",
        headers=headers,
        json={
                "direccion": "Av. Circunvalación 1301"
            }
    )  
    
    assert response.status_code == 200
    # Validar contra el schema
    sede = SedeOut(**response.json())
    assert isinstance(sede, SedeOut)
    assert sede.direccion == "Av. Circunvalación 1301"


def test_actualizar_sede_id_no_existe(client, token_factory):
    '''
    Test para probar que al actualizar datos de una sede con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/sedes/100",
        headers=headers,
        json={
                "direccion": "Av. Circunvalación 1301"
            }
    )    
    
    assert response.status_code == 404


def test_actualizar_sede_id_no_integer(client, token_factory):
    '''
    Test para probar que al actualizar datos de una sede con un id tipo no Integer se 
    genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/sedes/q",
        headers=headers,
        json={
                "direccion": "Av. Circunvalación 1301"
            }
    )    
    
    assert response.status_code == 422


def test_actualizar_sede_rol_invalido(client, token_factory):
    '''
    Test para probar que al actualizar datos de una sede con un rol no válido (vendedor) 
    se genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/sedes/1",
        headers=headers,
        json={
                "direccion": "Av. Circunvalación 1301"
            }
    )    
    
    assert response.status_code == 403


def test_actualizar_sede_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar actualizar una sede sin un JWT válido, genera 
    error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/sedes/1",
        headers=headers,
        json={
                "direccion": "Av. Circunvalación 1301"
            }
    )
    assert response.status_code == 401


# =============== Eliminar sede ===============

def test_eliminar_sede(client, token_factory):
    '''
    Test para probar eliminar datos de una sede usando ID. Esto es válido para los 
    usuarios con rol: administrador, ya que tienen permiso DELETE. 
    Primero se crea una sede y con su id retornado se busca para eliminar.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    
    # Crear una sede para luego eliminarla
    response = client.post(
        "/api/v1/sedes/",
        headers=headers,
        json={
                "nombre_sede": "La Serena II",
                "direccion": "Av. Balmaceda 951",
                "ciudad": "La Serena"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    sede = SedeOut(**response.json())
    assert isinstance(sede, SedeOut)
    id_sede_creado = sede.id_sede
    
    # Eliminar canal de venta utilizando el ID del canal de venta recien creado
    response = client.delete(
        f"/api/v1/sedes/{id_sede_creado}",
        headers=headers
    )    
    
    assert response.status_code == 204


def test_eliminar_sede_con_venta(client, token_factory):
    '''
    Test para probar eliminar datos de una sede usando ID pero con al menos una venta 
    registrada lo que retornara error 400 porque no se puede eliminar el canale de venta que 
    tiene ventas  registradas
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/sedes/1",
        headers=headers
    )
    
    assert response.status_code == 400


def test_eliminar_sede_id_no_existe(client, token_factory):
    '''
    Test para probar que al eliminar datos de una sede con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/sedes/100",
        headers=headers
    )    
    
    assert response.status_code == 404


def test_eliminar_sede_id_no_integer(client, token_factory):
    '''
    Test para probar que al eliminar datos de una sede con un id tipo no Integer 
    se genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/sedes/q",
        headers=headers
    )    
    
    assert response.status_code == 422


def test_eliminar_test_rol_invalido(client, token_factory):
    '''
    Test para probar que al eliminar datos de una sede con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/sedes/1",
        headers=headers
    )    
    
    assert response.status_code == 403


def test_eliminar_sede_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar eliminar una sede sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/sedes/1",
        headers=headers
    )
    assert response.status_code == 401