from app.schemas.empleado import EmpleadoOut


# =============== Listar empleados ===============

def test_listar_empleados(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir la lista
    de todos los empleados. Esto es válido para los usuarios con cualquiera de los roles: 
    administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/empleados/", headers=headers)
    assert response.status_code == 200
    # Parsear la lista de dicts a lista de schemas
    empleados = [EmpleadoOut(**e) for e in response.json()]
    # Validar
    assert len(empleados) > 0
    assert all(isinstance(e, EmpleadoOut) for e in empleados)


def test_listar_empleados_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna lista y genera error
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/empleados/", headers=headers)
    assert response.status_code == 401


# =============== Listar empleado usando su ID ===============

def test_datos_empleado_id(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido puede recibir los datos
    de un empleado por medio de su ID recibido. Esto es válido para los usuarios con cualquiera 
    de los roles: administrador, supervisor, vendedor ya que tienen permiso READ
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/empleados/1", headers=headers)
    assert response.status_code == 200
    # Validar contra el schema
    empleado = EmpleadoOut(**response.json())
    assert isinstance(empleado, EmpleadoOut)
    assert empleado.id_empleado == 1
    assert empleado.email == "juan.perez@example.com"


def test_datos_empleado_id_no_integer(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID de tipo
    no INTEGER no recibe informacion de empleado y genera un error 422 por validación del tipo
    de dato.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/empleados/q", headers=headers)
    assert response.status_code == 422


def test_datos_empleado_id_no_existe(client, token_factory):
    '''
    Test para probar que con un usuario autenticado con token válido pero usando un ID no existente
    en DB no recibe informacion de empleado y genera un error 404 por Empleado no encontrado.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.get("/api/v1/empleados/100", headers=headers)
    assert response.status_code == 404


def test_datos_empleado_id_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al recibir una request sin un JWT válido, no se retorna los datos del
    empleado del ID recibido
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.get("/api/v1/empleados/1", headers=headers)
    assert response.status_code == 401


# =============== Crear empleado ===============

def test_crear_empleado(client, token_factory):
    '''
    Test para probar crear un empleado. Esto es válido para los usuarios con cualquiera de los 
    roles: administrador, supervisor ya que tienen permiso CREATE
    '''
    token = token_factory("super", "user123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/empleados/",
        headers=headers,
        json={
                "nombre": "Luciano",
                "apellido": "Martin",
                "direccion": "Av. Salvador 123",
                "ciudad": "Coquimbo",
                "email": "luciano.martin@example.com"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    empleado = EmpleadoOut(**response.json())
    assert isinstance(empleado, EmpleadoOut)
    assert empleado.nombre == "Luciano"


def test_crear_empleado_rol_invalido(client, token_factory):
    '''
    Test para probar que al crear un empleado con un rol no válido (vendedor) se genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.post(
        "/api/v1/empleados/",
        headers=headers,
        json={
                "nombre": "Luciano",
                "apellido": "Martin",
                "direccion": "Av. Salvador 123",
                "ciudad": "Coquimbo",
                "email": "luciano.martin@example.com"
            }
    )    
    
    assert response.status_code == 403


def test_crear_empleado_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar crear un empleado sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.post(
        "/api/v1/empleados/",
        headers=headers,
        json={
                "nombre": "Luciano",
                "apellido": "Martin",
                "direccion": "Av. Salvador 123",
                "ciudad": "Coquimbo",
                "email": "luciano.martin@example.com"
            }
    )
    assert response.status_code == 401


# =============== Actualizar empleado ===============

def test_actualizar_empleado(client, token_factory):
    '''
    Test para probar actualizar datos de un empleado usando su ID. Esto es válido para los usuarios 
    con cualquiera de los roles: administrador, supervisor ya que tienen permiso UPDATE
    '''
    token = token_factory("super", "user123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/empleados/1",
        headers=headers,
        json={
                "direccion": "Av. Sin Nombre 765"
            }
    )  
    
    assert response.status_code == 200
    # Validar contra el schema
    empleado = EmpleadoOut(**response.json())
    assert isinstance(empleado, EmpleadoOut)
    assert empleado.direccion == "Av. Sin Nombre 765"


def test_actualizar_empleado_id_no_existe(client, token_factory):
    '''
    Test para probar que al actualizar datos de un empleado con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/empleados/100",
        headers=headers,
        json={
                "direccion": "Av. Sin Nombre 765"
            }
    )    
    
    assert response.status_code == 404


def test_actualizar_empleado_id_no_integer(client, token_factory):
    '''
    Test para probar que al actualizar datos de un empleado con un id tipo no Integer se 
    genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/empleados/q",
        headers=headers,
        json={
                "direccion": "Av. Sin Nombre 765"
            }
    )    
    
    assert response.status_code == 422


def test_actualizar_empleado_rol_invalido(client, token_factory):
    '''
    Test para probar que al actualizar datos de un empleado con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.put(
        "/api/v1/empleados/1",
        headers=headers,
        json={
                "direccion": "Av. Sin Nombre 765"
            }
    )    
    
    assert response.status_code == 403


def test_actualizar_empleado_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar actualizar un empleado sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/empleados/1",
        headers=headers,
        json={
                "direccion": "Av. Sin Nombre 765"
            }
    )
    assert response.status_code == 401


# =============== Eliminar empleado ===============

def test_eliminar_empleado(client, token_factory):
    '''
    Test para probar eliminar datos de un empleado usando ID. Esto es válido para los usuarios con 
    rol: administrador, ya que tienen permiso DELETE. 
    Primero se crea un empleado y con su id retornado se busca para eliminar.
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    
    # Crear usuario para luego eliminarlo
    response = client.post(
        "/api/v1/empleados/",
        headers=headers,
        json={
                "nombre": "Luciano",
                "apellido": "Martin",
                "direccion": "Av. Salvador 123",
                "ciudad": "Coquimbo",
                "email": "luciano.martin@example.com"
            }
    )    
    
    assert response.status_code == 201
    # Validar contra el schema
    empleado = EmpleadoOut(**response.json())
    assert isinstance(empleado, EmpleadoOut)
    id_empleado_creado = empleado.id_empleado
    
    # Eliminar usuario utilizando el ID del empleado recien creado
    response = client.delete(
        f"/api/v1/empleados/{id_empleado_creado}",
        headers=headers
    )    
    
    assert response.status_code == 204


def test_eliminar_empleado_con_venta(client, token_factory):
    '''
    Test para probar eliminar datos de un empleado usando ID pero con al menos una venta registrada
    lo que retornara error 400 porque no se puede eliminar el empleado que tiene ventas registradas
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/empleados/1",
        headers=headers
    )    
    
    assert response.status_code == 400
    

def test_eliminar_empleado_id_no_existe(client, token_factory):
    '''
    Test para probar que al eliminar datos de un empleado con un id no registrado en DB se 
    genera un error 404
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/empleados/100",
        headers=headers
    )    
    
    assert response.status_code == 404


def test_eliminar_empleado_id_no_integer(client, token_factory):
    '''
    Test para probar que al eliminar datos de un empleado con un id tipo no Integer se 
    genera un error 422
    '''
    token = token_factory("admin", "admin123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/empleados/q",
        headers=headers
    )    
    
    assert response.status_code == 422


def test_eliminar_empleado_rol_invalido(client, token_factory):
    '''
    Test para probar que al eliminar datos de un empleado con un rol no válido (vendedor) se 
    genera un error 403
    '''
    token = token_factory("vendedor", "sales123")
    headers = {"Authorization": f"{token.token_type} {token.access_token}"}
    response = client.delete(
        "/api/v1/empleados/1",
        headers=headers
    )    
    
    assert response.status_code == 403


def test_eliminar_empleado_jwt_invalido(client, token_invalido):
    '''
    Test para probar que al intentar eliminar un empleado sin un JWT válido, genera error 401.
    '''
    headers = {"Authorization": f"{token_invalido.token_type} {token_invalido.access_token}"}
    response = client.put(
        "/api/v1/empleados/1",
        headers=headers
    )
    assert response.status_code == 401