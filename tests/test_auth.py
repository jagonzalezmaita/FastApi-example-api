
def test_login_ok(client):
    '''
    Test para comprobar que al hacer login con un usuario registrado en DB, se crea un JWT
    al autenticar correctamente con los datos recibidos.
    '''
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"] != ''
    assert data['token_type'] == 'bearer'


def test_login_fail(client):
    '''
    Test para comprobar que al hacer login con un usuario NO registrado en DB, se un error 401.
    '''
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "wrong", "password": "wrong"}
    )
    assert response.status_code == 401


def test_login_fail_password(client):
    '''
    Test para comprobar que al hacer login con un usuario registrado en DB pero con password
    incorrecta se un error 401.
    '''
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401