def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email": "test123@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Rohit"
    assert data["email"] == "test123@example.com"

def test_hashed_password(client):
    response = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email": "test123@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert "hashed_password" not in data
    assert "password" not in data

def test_duplicate_email(client):
    response1 = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )

    assert response1.status_code == 201

    # check with the second user
    response2 = client.post(
        "/users",
        json={
            "name" : "Aryan",
            "email" : "test123@example.com",
            "password" : "Mypass@123789"
        }
    )

    assert response2.status_code == 409

def test_missing_email(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "password" : "password123"
        }
    )

    assert response.status_code == 422

def test_missing_password(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com"
        }
    )

    assert response.status_code == 422

def test_invalid_email(client):
    response = client.post(
        "/users",
        json={
            "name":"Rohit",
            "email":"testexample.com",
            "password": "password123"
        }
    )
    assert response.status_code == 422

def test_password_lenght(client):
    response = client.post(
            "/users",
            json={
                "name":"Rohit",
                "email":"test123@example.com",
                "password":"pas123"
            }
        )
    assert response.status_code == 422

def missing_name(client):
    response = client.post(
            "/users",
            json={
                "email":"test123@example.com",
                "password":"pas123"
            }
        )
    assert response.status_code == 422